import argparse, json
from ddg_openclaw_router.installer import install, uninstall

def main() -> None:
    p = argparse.ArgumentParser(prog="ddg-openclaw-router", description="Make DDG the default provider in Pi/OpenClaw.")
    sub = p.add_subparsers(dest="cmd", required=True)
    i = sub.add_parser("install"); i.add_argument("--config"); i.add_argument("--no-default", action="store_true")
    u = sub.add_parser("uninstall"); u.add_argument("--config")
    a = p.parse_args()
    if a.cmd == "install":
        print(json.dumps(install(config_path=a.config, set_default=not a.no_default), indent=2))
    else:
        print(json.dumps(uninstall(config_path=a.config), indent=2))

if __name__ == "__main__":
    main()
