"""SSH transport helpers for future physical or virtual routers."""

from __future__ import annotations

from dataclasses import dataclass


@dataclass
class SshDevice:
    """Small Paramiko-backed SSH command helper.

    Namespace execution is used for the local simulation. This class shows the
    transport boundary we would use for real routers or FRR containers.
    """

    host: str
    username: str
    password: str
    port: int = 22
    timeout: int = 15

    def run(self, command: str) -> str:
        try:
            import paramiko
        except ImportError as exc:
            raise RuntimeError(
                "Paramiko is required for SSH support. "
                "Install dependencies with: pip install -r requirements.txt"
            ) from exc

        client = paramiko.SSHClient()
        client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
        try:
            client.connect(
                self.host,
                port=self.port,
                username=self.username,
                password=self.password,
                timeout=self.timeout,
                look_for_keys=False,
                allow_agent=False,
            )
            _, stdout, stderr = client.exec_command(command, timeout=self.timeout)
            stdout_text = stdout.read().decode()
            stderr_text = stderr.read().decode()
            exit_status = stdout.channel.recv_exit_status()
            if exit_status != 0:
                raise RuntimeError(
                    f"SSH command failed on {self.host}: {command}\n"
                    f"stdout: {stdout_text}\nstderr: {stderr_text}"
                )
            return stdout_text
        finally:
            client.close()
