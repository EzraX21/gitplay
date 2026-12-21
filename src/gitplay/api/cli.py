from __future__ import annotations

import argparse
import sys

from gitplay.api import GitPlayError, login, logout


def build_parser() -> argparse.ArgumentParser:
    """Build the argparse tree for the ``gitplay`` command."""
    parser = argparse.ArgumentParser(prog="gitplay", description="浏览和管理你的 GitHub 仓库")
    sub = parser.add_subparsers(dest="command")

    sub.add_parser("whoami", help="显示当前登录的 GitHub 账号")
    sub.add_parser("logout", help="删除本地保存的令牌")

    list_parser = sub.add_parser("repos", help="列出仓库")
    list_parser.add_argument("--visibility", choices=["all", "public", "private"])
    list_parser.add_argument(
        "--affiliation", choices=["owner", "collaborator", "organization_member"]
    )
    list_parser.add_argument("--type", choices=["all", "owner", "public", "private", "member"])
    list_parser.add_argument("--sort", choices=["created", "updated", "pushed", "full_name"])
    list_parser.add_argument("--direction", choices=["asc", "desc"])
    list_parser.add_argument("--limit", type=int, default=20)

    show_parser = sub.add_parser("repo", help="显示单个仓库")
    show_parser.add_argument("full_name", help="owner/name")

    create_parser = sub.add_parser("create", help="创建仓库")
    create_parser.add_argument("name")
    create_parser.add_argument("--description")
    create_parser.add_argument("--private", action="store_true")
    create_parser.add_argument("--no-init", action="store_true", help="不创建初始提交")
    return parser


def run(args: argparse.Namespace) -> None:
    """Dispatch one parsed command.

    ``logout`` runs without a client; everything else signs in first so the
    same token handling applies to every subcommand.
    """
    if args.command == "logout":
        logout()
        print("已删除本地保存的令牌")
        return

    client = login()

    if args.command == "whoami":
        profile = client.profile()
        print(f"{profile.login} ({profile.name or '未设置昵称'})")
        print(f"公开仓库 {profile.public_repos} 个，关注者 {profile.followers} 人")
        return

    if args.command == "repos":
        for repo in client.list_repositories(
            visibility=args.visibility,
            affiliation=args.affiliation,
            type=args.type,
            sort=args.sort,
            direction=args.direction,
            limit=args.limit,
        ):
            print(f"{repo.full_name}  [{repo.language or '-'}]  ★{repo.stargazers_count}")
        return

    if args.command == "repo":
        repo = client.repository(args.full_name)
        print(f"{repo.full_name}")
        print(f"  {repo.description or '无描述'}")
        print(f"  分支 {repo.default_branch}  私有 {repo.private}  归档 {repo.archived}")
        print(f"  {repo.html_url}")
        return

    if args.command == "create":
        repo = client.create_repository(
            args.name,
            description=args.description,
            private=args.private,
            auto_init=not args.no_init,
        )
        print(f"已创建 {repo.full_name}: {repo.html_url}")
        return

    build_parser().print_help()


def main(argv: list[str] | None = None) -> int:
    """Console entry point; returns the process exit code."""
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        run(args)
    except GitPlayError as exc:
        print(f"错误: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
