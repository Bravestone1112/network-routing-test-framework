"""FRRouting-backed router implementation."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

from framework.protocols.bgp import BgpConfig
from framework.protocols.ospf import OspfConfig
from framework.routers.config_renderer import ConfigRenderer
from framework.routers.router import Router


@dataclass
class FrrRouter(Router):
    """Router implementation backed by FRRouting daemons."""

    runtime_root: Path = Path("/tmp/network-routing-test-framework")

    @property
    def runtime_dir(self) -> Path:
        return self.runtime_root / self.namespace_name

    @property
    def frr_config_path(self) -> Path:
        return self.runtime_dir / "frr.conf"

    @property
    def zebra_config_path(self) -> Path:
        return self.runtime_dir / "zebra.conf"

    def prepare_runtime(self) -> None:
        self.runtime_dir.mkdir(parents=True, exist_ok=True)
        self.zebra_config_path.write_text("hostname zebra\nlog file zebra.log\n", encoding="utf-8")

    def render_ospf_config(
        self,
        ospf_config: OspfConfig,
        renderer: ConfigRenderer,
    ) -> str:
        ospf_config.validate()
        return renderer.render(
            "ospf.conf.j2",
            router_name=self.name,
            router_id=ospf_config.router_id,
            networks=ospf_config.networks,
            passive_interfaces=ospf_config.passive_interfaces,
        )

    def write_ospf_config(self, ospf_config: OspfConfig, renderer: ConfigRenderer) -> Path:
        self.prepare_runtime()
        config_text = self.render_ospf_config(ospf_config, renderer)
        self.frr_config_path.write_text(config_text, encoding="utf-8")
        return self.frr_config_path

    def render_bgp_config(self, bgp_config: BgpConfig, renderer: ConfigRenderer) -> str:
        return renderer.render(
            "bgp.conf.j2",
            router_name=self.name,
            local_as=bgp_config.local_as,
            router_id=bgp_config.router_id,
            neighbors=bgp_config.neighbors,
            networks=bgp_config.networks,
        )

    def write_bgp_config(self, bgp_config: BgpConfig, renderer: ConfigRenderer) -> Path:
        self.prepare_runtime()
        config_text = self.render_bgp_config(bgp_config, renderer)
        self.frr_config_path.write_text(config_text, encoding="utf-8")
        return self.frr_config_path

    def start_ospf(self) -> None:
        """Start zebra and ospfd inside the router namespace.

        The exact daemon paths match common Ubuntu FRRouting packages.
        """

        self.prepare_runtime()
        self.run(
            [
                "/usr/lib/frr/zebra",
                "-d",
                "-f",
                str(self.zebra_config_path),
                "-i",
                str(self.runtime_dir / "zebra.pid"),
                "-z",
                str(self.runtime_dir / "zebra.api"),
            ]
        )
        self.run(
            [
                "/usr/lib/frr/ospfd",
                "-d",
                "-f",
                str(self.frr_config_path),
                "-i",
                str(self.runtime_dir / "ospfd.pid"),
                "-z",
                str(self.runtime_dir / "zebra.api"),
            ]
        )

    def stop_frr(self) -> None:
        self.run(["pkill", "-f", "bgpd"], check=False)
        self.run(["pkill", "-f", "ospfd"], check=False)
        self.run(["pkill", "-f", "zebra"], check=False)

    def start_bgp(self) -> None:
        self.prepare_runtime()
        self.run(
            [
                "/usr/lib/frr/zebra",
                "-d",
                "-f",
                str(self.zebra_config_path),
                "-i",
                str(self.runtime_dir / "zebra.pid"),
                "-z",
                str(self.runtime_dir / "zebra.api"),
            ]
        )
        self.run(
            [
                "/usr/lib/frr/bgpd",
                "-d",
                "-f",
                str(self.frr_config_path),
                "-i",
                str(self.runtime_dir / "bgpd.pid"),
                "-z",
                str(self.runtime_dir / "zebra.api"),
            ]
        )
