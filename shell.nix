{
  pkgs ? import (fetchTarball {
    url = "https://github.com/NixOS/nixpkgs/archive/nixpkgs-unstable.tar.gz";
  }) { },
}:

pkgs.mkShell {
  packages = with pkgs; [
    codecrafters-cli
    python314
    uv
  ];
}
