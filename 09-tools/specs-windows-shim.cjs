// specs-windows-shim.cjs — workaround for a Windows bug in @directededges/specs-cli 0.36.0.
//
// CombinedFileWriter finds parent folders with path.lastIndexOf('/'). Windows paths use
// backslashes, so no folder is created and `specs generate` fails with ENOENT after
// printing a success line. macOS and Linux are not affected.
//
// Use only on Windows, and delete once a fixed CLI ships:
//   NODE_OPTIONS="--require <abs-path>/09-tools/specs-windows-shim.cjs" specs generate ...
const fs = require('fs');
const path = require('path');

const original = fs.writeFile;
fs.writeFile = function writeFileWithParents(file, ...rest) {
  if (typeof file === 'string') {
    try { fs.mkdirSync(path.dirname(file), { recursive: true }); } catch { /* writeFile reports the real error */ }
  }
  return original.call(this, file, ...rest);
};
