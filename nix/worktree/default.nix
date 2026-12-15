{pkgs}: let
  tool = pkgs.writeShellApplication {
    name = "worktree";
    meta.mainProgram = "worktree";
    runtimeInputs = [pkgs.gitMinimal];
    text = ''
      exec ${pkgs.python3}/bin/python3 -EB ${./main.py} "$@"
    '';
    passthru.shellHook = ''
      WORKTREE_BUILD_DIR="$(${pkgs.lib.getExe tool} prepare)" || exit $?
      if [ -n "$WORKTREE_BUILD_DIR" ]; then
        export WORKTREE_BUILD_DIR
      else
        unset WORKTREE_BUILD_DIR
      fi
    '';
  };
in
  tool
