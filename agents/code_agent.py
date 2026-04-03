#!/usr/bin/env python3
"""Code Agent - Analyzes code repositories and proposes improvements."""

import json
from pathlib import Path
from typing import Dict, List, Optional
from dataclasses import dataclass


@dataclass
class CodeAnalysis:
    """Code analysis results."""
    repository: str
    file_count: int
    total_lines: int
    languages: Dict[str, int]
    issues: List[str]
    recommendations: List[str]


class CodeAgent:
    """Analyzes code and generates improvement proposals."""

    LANGUAGE_EXTENSIONS = {
        "python": [".py"],
        "javascript": [".js", ".jsx"],
        "typescript": [".ts", ".tsx"],
        "go": [".go"],
        "rust": [".rs"],
        "java": [".java"],
        "cpp": [".cpp", ".cc", ".cxx", ".h"],
    }

    def __init__(self):
        self.analyses: Dict[str, CodeAnalysis] = {}

    def analyze_repository(self, repo_path: str) -> CodeAnalysis:
        """Analyze a repository structure."""
        path = Path(repo_path)
        if not path.exists():
            raise ValueError(f"Repository path not found: {repo_path}")

        file_count = 0
        total_lines = 0
        languages = {}
        issues = []
        recommendations = []

        # Count files and lines by language
        for file_path in path.rglob("*"):
            if file_path.is_file() and not file_path.name.startswith("."):
                file_count += 1

                # Detect language
                suffix = file_path.suffix.lower()
                for lang, extensions in self.LANGUAGE_EXTENSIONS.items():
                    if suffix in extensions:
                        languages[lang] = languages.get(lang, 0) + 1
                        try:
                            with open(file_path, "r", encoding="utf-8") as f:
                                total_lines += len(f.readlines())
                        except:
                            pass

        # Generate issues and recommendations
        if "tests" not in [d.name for d in path.iterdir() if d.is_dir()]:
            issues.append("Missing tests/ directory")
            recommendations.append("Create a tests/ directory with unit tests")

        if not (path / "README.md").exists():
            issues.append("Missing README.md")
            recommendations.append("Add comprehensive README.md documentation")

        if not (path / ".gitignore").exists():
            issues.append("Missing .gitignore")
            recommendations.append("Add .gitignore file with common patterns")

        if total_lines > 10000 and file_count < 50:
            issues.append("Large files - consider splitting into modules")
            recommendations.append("Refactor large files into smaller modules")

        if not languages:
            recommendations.append("Add source code files")

        analysis = CodeAnalysis(
            repository=path.name,
            file_count=file_count,
            total_lines=total_lines,
            languages=languages,
            issues=issues,
            recommendations=recommendations,
        )

        self.analyses[path.name] = analysis
        return analysis

    def generate_improvement_proposal(
        self,
        repository: str,
        focus_area: Optional[str] = None,
    ) -> Dict:
        """Generate an improvement proposal for a repository."""
        if repository not in self.analyses:
            raise ValueError(f"No analysis found for {repository}")

        analysis = self.analyses[repository]

        proposal = {
            "repository": repository,
            "analysis_date": str(Path.cwd()),
            "current_state": {
                "files": analysis.file_count,
                "lines_of_code": analysis.total_lines,
                "languages": analysis.languages,
            },
            "identified_issues": analysis.issues,
            "recommendations": analysis.recommendations,
            "suggested_tasks": [],
        }

        # Generate suggested tasks from recommendations
        for recommendation in analysis.recommendations:
            proposal["suggested_tasks"].append({
                "title": recommendation,
                "priority": "medium",
                "description": f"Implement: {recommendation}",
            })

        return proposal

    def propose_github_issues(
        self,
        repository: str,
        proposal: Dict,
    ) -> List[Dict]:
        """Convert improvement proposal into GitHub issues."""
        issues = []

        for task in proposal["suggested_tasks"]:
            issue = {
                "title": task["title"],
                "description": task["description"],
                "repository": repository,
                "labels": ["improvement", "code-quality"],
                "priority": task["priority"],
            }
            issues.append(issue)

        return issues


def main():
    """CLI interface for code analysis."""
    import argparse

    parser = argparse.ArgumentParser(description="Zayvora Code Agent")
    subparsers = parser.add_subparsers(dest="command", help="Command to execute")

    # Analyze
    analyze_parser = subparsers.add_parser("analyze", help="Analyze repository")
    analyze_parser.add_argument("repo_path", help="Repository path")

    # Propose
    propose_parser = subparsers.add_parser(
        "propose", help="Generate improvement proposal"
    )
    propose_parser.add_argument("repo_name", help="Repository name")

    args = parser.parse_args()
    agent = CodeAgent()

    try:
        if args.command == "analyze":
            analysis = agent.analyze_repository(args.repo_path)
            print(f"\nAnalysis: {analysis.repository}")
            print(f"  Files: {analysis.file_count}")
            print(f"  Lines: {analysis.total_lines}")
            print(f"  Languages: {analysis.languages}")
            if analysis.issues:
                print(f"  Issues:")
                for issue in analysis.issues:
                    print(f"    - {issue}")

        elif args.command == "propose":
            proposal = agent.generate_improvement_proposal(args.repo_name)
            print(json.dumps(proposal, indent=2))

        else:
            parser.print_help()

    except Exception as e:
        print(f"✗ Error: {e}")
        return 1

    return 0


if __name__ == "__main__":
    exit(main())
