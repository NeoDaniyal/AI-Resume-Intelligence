
def extract_projects(sections: dict) -> list:

    project_text = sections.get(
        "projects",
        ""
    )

    if not project_text:
        return []

    lines = [
        line.strip()
        for line in project_text.splitlines()
        if line.strip()
    ]

    projects = []

    current_project = []

    for line in lines:

        # A new project may begin with a bullet,
        # numbered heading, or a standalone title.
        is_new_project = (
            line.startswith(("-", "*", "•"))
            or line[:1].isdigit()
        )

        if is_new_project and current_project:

            projects.append({
                "source_text": "\n".join(
                    current_project
                )
            })

            current_project = []

        current_project.append(line)

    if current_project:

        projects.append({
            "source_text": "\n".join(
                current_project
            )
        })

    return projects
