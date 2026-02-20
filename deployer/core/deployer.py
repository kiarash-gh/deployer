import paramiko
from datetime import datetime
import urllib.parse
from .models import GitCredentials


def run_command(ssh, command):
    stdin, stdout, stderr = ssh.exec_command(command)
    exit_status = stdout.channel.recv_exit_status()
    output = stdout.read().decode()
    error = stderr.read().decode()
    return exit_status, output, error

import urllib.parse
from .models import GitCredentials

def deploy_client(client, client_apps, deployment):
    # Get default git credentials
    git_creds = GitCredentials.objects.first()
    if not git_creds:
        raise Exception("Please configure Git credentials in admin panel")

    git_user = urllib.parse.quote(git_creds.username)
    git_pass = urllib.parse.quote(git_creds.password)

    ssh = paramiko.SSHClient()
    ssh.set_missing_host_key_policy(paramiko.AutoAddPolicy())
    ssh.connect(
        hostname=client.ip,
        port=client.port,
        username=client.username,
        password=client.password,
    )

    deployment.status = "running"
    deployment.save()
    logs = ""

    try:
        for client_app in client_apps:
            app_name = client_app.app.name
            branch = client_app.branch

            # full repo URL with credentials
            repo_url = f"http://{git_user}:{git_pass}@81.16.121.235:8888/yecomerp/{app_name}.git"

            command = f"""
            cd {client.bench_path}/apps/{app_name} &&
            git fetch {repo_url} {branch} &&
            git checkout {branch} &&
            git pull {repo_url} {branch}
            """

            status, out, err = run_command(ssh, command)
            if status != 0:
                raise Exception(f"{app_name} pull failed:\n{err}")

            logs += f"✅ {app_name} pull done\n"

        # migrate
        command = f"cd {client.bench_path} && bench --site {client.site_name} migrate > /dev/null 2>&1"
        status, out, err = run_command(ssh, command)
        if status != 0:
            raise Exception(f"Migration failed:\n{err}")
        logs += "✅ Migration done\n"

        # build
        command = f"cd {client.bench_path} && bench build > /dev/null 2>&1"
        status, out, err = run_command(ssh, command)
        if status != 0:
            raise Exception(f"Build failed:\n{err}")
        logs += "✅ Build done\n"

        # restart
        command = f"cd {client.bench_path} && bench restart > /dev/null 2>&1"
        status, out, err = run_command(ssh, command)
        if status != 0:
            raise Exception(f"Restart failed:\n{err}")
        logs += "✅ Restart done\n"

        deployment.status = "success"

    except Exception as e:
        logs += f"❌ ERROR:\n{str(e)}"
        deployment.status = "failed"

    deployment.logs = logs
    deployment.finished_at = datetime.now()
    deployment.save()
    ssh.close()