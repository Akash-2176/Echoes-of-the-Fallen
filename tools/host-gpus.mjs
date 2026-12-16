/* The physical display adapters on the machine that ran a measurement, for the evidence reports.
   WebGPU in Chrome hides the adapter description, so this host-side list is what names the GPU.
   Windows only (Win32_VideoController); on other hosts it returns an empty list. */
import { execFileSync } from 'node:child_process';

export function hostGpus() {
  if (process.platform !== 'win32') return [];
  try {
    const out = execFileSync('powershell.exe', [
      '-NoProfile', '-Command',
      'Get-CimInstance Win32_VideoController | Select-Object Name,DriverVersion,AdapterRAM | ConvertTo-Json -Compress',
    ], { encoding: 'utf8' });
    const parsed = JSON.parse(out);
    return (Array.isArray(parsed) ? parsed : [parsed]).map((g) => ({
      name: g.Name, driver: g.DriverVersion,
    }));
  } catch {
    return [];
  }
}
