from pathlib import Path

import pytest

from framework.failures.injector import FailureInjector
from framework.packet.parser import has_ospf_hello, parse_ospf_packets
from framework.reporting.report import HtmlReport
from framework.utils.command import CommandResult


class FakeRunner:
    def __init__(self) -> None:
        self.commands: list[tuple[str, ...]] = []

    def run_in_namespace(self, namespace, command, *, check=True, timeout=30):
        full_command = ("ip", "netns", "exec", namespace, *tuple(command))
        self.commands.append(full_command)
        return CommandResult(full_command, 0, "", "")


def test_failure_injector_generates_packet_drop_and_delay_commands():
    runner = FakeRunner()
    injector = FailureInjector(runner=runner)

    injector.add_packet_drop("rt-r1", "r1-eth12", percent=25)
    injector.add_delay("rt-r1", "r1-eth12", milliseconds=100)

    assert (
        "ip",
        "netns",
        "exec",
        "rt-r1",
        "tc",
        "qdisc",
        "replace",
        "dev",
        "r1-eth12",
        "root",
        "netem",
        "loss",
        "25%",
    ) in runner.commands
    assert (
        "ip",
        "netns",
        "exec",
        "rt-r1",
        "tc",
        "qdisc",
        "replace",
        "dev",
        "r1-eth12",
        "root",
        "netem",
        "delay",
        "100ms",
    ) in runner.commands


def test_failure_injector_rejects_invalid_loss_percent():
    injector = FailureInjector(runner=FakeRunner())

    with pytest.raises(ValueError, match="between 0 and 100"):
        injector.add_packet_drop("rt-r1", "r1-eth12", percent=120)


def test_ospf_packet_parser_detects_hello_packet():
    tcpdump_text = (
        "12:00:00.000000 IP 10.0.12.1 > 224.0.0.5: OSPFv2, Hello, length 48\n"
    )

    packets = parse_ospf_packets(tcpdump_text)

    assert has_ospf_hello(tcpdump_text)
    assert packets[0].packet_type == "hello"
    assert packets[0].source == "10.0.12.1"
    assert packets[0].destination == "224.0.0.5"


def test_html_report_writes_pass_fail_summary(tmp_path: Path):
    report = HtmlReport("Routing Test Report", tmp_path / "report.html")

    report.add_entry("ospf convergence", "pass", duration_seconds=1.234)
    report.add_entry("link failure", "fail", details="route did not recover")
    output_path = report.write()

    html = output_path.read_text(encoding="utf-8")
    assert "Routing Test Report" in html
    assert "ospf convergence" in html
    assert "PASS" in html
    assert "route did not recover" in html
