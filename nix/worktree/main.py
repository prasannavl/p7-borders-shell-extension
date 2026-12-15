"""Prepare Git-derived build directories or run a command with them."""

import argparse
import os
import stat
import subprocess
from pathlib import Path


def require(ok, message):
    if not ok:
        raise ValueError(message)


def inside(root, relative):
    path = root / relative
    require(
        not Path(relative).is_absolute()
        and ".." not in Path(relative).parts
        and path.resolve() == path,
        f"unsafe path: {path}",
    )
    return path


def checkout(directory):
    require(
        not any(os.getenv(k) for k in ("GIT_DIR", "GIT_WORK_TREE", "GIT_COMMON_DIR")),
        "unset Git directory overrides",
    )
    # Unpacked sources and the primary checkout use their own defaults.
    if not any(os.path.lexists(p / ".git") for p in (directory, *directory.parents)):
        return None
    result = subprocess.check_output(
        [
            "git",
            "-C",
            directory,
            "rev-parse",
            "--path-format=absolute",
            "--git-common-dir",
            "--git-dir",
            "--show-toplevel",
        ],
        text=True,
    )
    common, admin, tree = map(Path, result.splitlines())
    if admin == common:
        return None
    require(
        common.name == ".git"
        and admin.parent == common / "worktrees"
        and admin.resolve() == admin
        and inside(tree, ".git").is_file(),
        "expected a linked worktree",
    )
    backref = inside(admin, "gitdir").read_text().rstrip("\n")
    require((admin / backref).resolve() == tree / ".git", "Git worktree mismatch")
    require(
        all(p.stat().st_uid == os.getuid() for p in (admin, common, tree, common.parent)),
        "foreign checkout owner",
    )
    return tree, common.parent, admin.name


def check_dir(path):
    info = path.lstat()
    require(
        stat.S_ISDIR(info.st_mode) and info.st_uid == os.getuid() and not info.st_mode & 0o022,
        f"unsafe build directory: {path}",
    )


def cache_dir(base, relative):
    path = base
    for part in relative.parts:
        path /= part
        path.mkdir(mode=0o700, exist_ok=True)
        check_dir(path)
    return path


def main():
    parser = argparse.ArgumentParser(prog="worktree", description=__doc__)
    actions = parser.add_subparsers(required=True)
    init = actions.add_parser("prepare", help="prepare and print the linked build directory")
    init.add_argument("checkout", nargs="?", type=Path, default=Path.cwd())
    execute = actions.add_parser("exec", help="prepare here and run COMMAND [ARGS...]")
    execute.add_argument("command", nargs=argparse.REMAINDER)
    args = parser.parse_args()
    command = getattr(args, "command", None)
    if command is not None:
        if command[:1] == ["--"]:
            command = command[1:]
        if not command:
            execute.error("expected -- COMMAND [ARGS...]")
    try:
        linked = checkout(getattr(args, "checkout", Path.cwd()).resolve(strict=True))
        os.environ.pop("WORKTREE_BUILD_DIR", None)
        if linked:
            _, primary, name = linked
            build = cache_dir(primary, Path(".cache/build") / name)
            os.environ["WORKTREE_BUILD_DIR"] = str(build)
            if command is None:
                print(build)
    except (ValueError, OSError, subprocess.SubprocessError) as exc:
        parser.exit(2, f"worktree: {exc}\n")
    if command is not None:
        try:
            os.execvp(command[0], command)
        except OSError as exc:
            parser.exit(127 if isinstance(exc, FileNotFoundError) else 126, f"worktree: {exc}\n")


if __name__ == "__main__":
    main()
