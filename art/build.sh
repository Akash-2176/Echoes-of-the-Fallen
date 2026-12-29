#!/bin/sh
# art/build.sh <group>/<model> [more...]   Rebuilds models with Blender.
cd "$(dirname "$0")/.."
for m in "$@"; do
  "/c/Program Files/Blender Foundation/Blender 4.5/blender.exe" -b --factory-startup -t 4 --python-exit-code 1 -P "art/${m%.py}.py" 2>&1 | grep -E 'MODEL|TIME|Error|error|Traceback|File "|line ' 
done
