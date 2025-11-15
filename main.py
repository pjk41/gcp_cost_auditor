from core.config_loader import load_config
from core.dispatcher import Dispatcher
from output.report_builder import build_report


def main():
    # Load config
    config = load_config("config.yaml")

    # Extract the first project from the list
    if "projects" not in config or not config["projects"]:
        raise ValueError("No projects found in config.yaml")

    project_id = config["projects"][0]

    # Initialize dispatcher with project_id
    dispatcher = Dispatcher(project_id, config)

    # Run all scanners
    results = dispatcher.run()

    # Build HTML report
    report = build_report(results)
    with open("report.html", "w") as f:
        f.write(report)

    print("Audit completed. Report saved to report.html")


if __name__ == "__main__":
    main()
