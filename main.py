from core.config_loader import load_config
from core.dispatcher import Dispatcher
from output.report_builder import build_report


def main():
    # Load config
    config = load_config("config.yaml")

    # Ensure project list exists
    if "projects" not in config or not config["projects"]:
        raise ValueError("No projects found in config.yaml")

    # Initialize dispatcher (NO project_id here)
    dispatcher = Dispatcher(config)

    # Run all scanners for all projects
    results = dispatcher.run()

    # Build HTML report
    report = build_report(results)
    with open("report.html", "w") as f:
        f.write(report)

    print("Audit completed. Report saved to report.html")


if __name__ == "__main__":
    main()
