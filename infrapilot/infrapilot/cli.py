"""InfraPilot v3.0.0 Production CLI (`infrapilot`)."""
import json
import click
from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from .store import ControlPlaneStore, DEFAULT_DB_PATH
from .workspace import WorkspaceFileEngine
from .executors import DockerExecutor, NagiosExecutor, AnsibleExecutor, TerraformExecutor

console = Console()


def _root(ctx):
    ws = ctx.obj["store"].get_workspace()
    if not ws:
        raise click.ClickException("No workspace connected. Run: infrapilot connect <name> <path>")
    return ws["root_path"]


@click.group()
@click.option("--db-path", default=DEFAULT_DB_PATH)
@click.option("--json", "as_json", is_flag=True)
@click.pass_context
def cli(ctx, db_path, as_json):
    """InfraPilot v3.0 — Production DevOps Control Plane CLI (Docker, Nagios, Ansible, Terraform)."""
    ctx.ensure_object(dict)
    ctx.obj["store"] = ControlPlaneStore(db_path=db_path)
    ctx.obj["json"] = as_json


@cli.command("status")
@click.pass_context
def cmd_status(ctx):
    st: ControlPlaneStore = ctx.obj["store"]
    data = {
        "status": "ONLINE",
        "version": "3.0.0",
        "workspaces": st.list_workspaces(),
        "integrations": st.list_integrations(),
        "open_incidents": len([i for i in st.list_incidents() if i["status"] == "OPEN"]),
    }
    if ctx.obj["json"]:
        click.echo(json.dumps(data, indent=2))
        return
    console.print(Panel(
        f"[bold cyan]InfraPilot Control Plane v3.0.0[/bold cyan]  |  [bold green]● ONLINE[/bold green]\n"
        f"Connected Workspaces: {len(data['workspaces'])}  |  Tools: {len(data['integrations'])}  |  Open Incidents: {data['open_incidents']}",
        title="InfraPilot Status", border_style="cyan"
    ))


@cli.command("connect")
@click.argument("name")
@click.argument("root_path")
@click.option("--endpoint", default="http://127.0.0.1:5101")
@click.pass_context
def cmd_connect(ctx, name, root_path, endpoint):
    """Connect an application workspace directory (gives InfraPilot DevOps file R/W access)."""
    res = ctx.obj["store"].connect_workspace(name, root_path, endpoint)
    if ctx.obj["json"]:
        click.echo(json.dumps(res, indent=2))
        return
    console.print(f"[green]✔ Connected Workspace:[/green] [bold]{res['name']}[/bold] ({res['root_path']})")


@cli.group("files")
def files_group():
    """Real CRUD on connected application DevOps files."""
    pass


@files_group.command("list")
@click.option("--category", default="all")
@click.pass_context
def files_list(ctx, category):
    rows = WorkspaceFileEngine(_root(ctx)).list_files(category=category)
    if ctx.obj["json"]:
        click.echo(json.dumps(rows, indent=2))
        return
    tbl = Table(title="Connected Application DevOps Files")
    tbl.add_column("Path", style="cyan")
    tbl.add_column("Category", style="magenta")
    tbl.add_column("Size", justify="right")
    for r in rows:
        tbl.add_row(r["path"], r["category"], f"{r['size_bytes']} B")
    console.print(tbl)


@cli.group("nagios")
def nagios_group():
    """Nagios active health checks & .cfg CRUD."""
    pass


@nagios_group.command("check")
@click.pass_context
def nagios_check(ctx):
    res = NagiosExecutor(_root(ctx)).run_active_checks()
    if ctx.obj["json"]:
        click.echo(json.dumps(res, indent=2))
        return
    for r in res["results"]:
        color = "green" if r["state"] == "OK" else ("yellow" if r["state"] == "WARNING" else "red")
        console.print(f"[{color}][{r['state']}][/{color}] {r['service_description']} -> {r['output']}")


@cli.group("ansible")
def ansible_group():
    """Ansible playbook CRUD & live execution."""
    pass


@ansible_group.command("run")
@click.argument("playbook_rel_path")
@click.pass_context
def ansible_run(ctx, playbook_rel_path):
    res = AnsibleExecutor(_root(ctx)).run_playbook(playbook_rel_path)
    if ctx.obj["json"]:
        click.echo(json.dumps(res, indent=2))
        return
    console.print(Panel(res["stdout"], title=f"Ansible Run: {playbook_rel_path} ({res['status']})", border_style="green" if res["failed"] == 0 else "red"))


@cli.group("terraform")
def tf_group():
    """Terraform .tf CRUD, plan & apply."""
    pass


@tf_group.command("plan")
@click.pass_context
def tf_plan(ctx):
    res = TerraformExecutor(_root(ctx)).plan()
    if ctx.obj["json"]:
        click.echo(json.dumps(res, indent=2))
        return
    console.print(Panel(res["stdout"], title="Terraform Plan", border_style="cyan"))


@tf_group.command("apply")
@click.pass_context
def tf_apply(ctx):
    res = TerraformExecutor(_root(ctx)).apply()
    if ctx.obj["json"]:
        click.echo(json.dumps(res, indent=2))
        return
    console.print(Panel(res["stdout"], title="Terraform Apply", border_style="green"))


if __name__ == "__main__":
    cli()
