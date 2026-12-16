<#
  Automated intelligibility proxy for the synthesized voice (P1 voice gate support).
  Runs the offline Windows speech recognizer (System.Speech, en-US desktop recognizer) on
  16 kHz mono WAV files and reports, per file:
    dictation   free dictation, scored word-for-word against the expected line
    closedSet   which of a set of confusable sentences the recognizer ranks first (accepted or
                rejected), with its confidence and the runner-up
  This is a test tool only. Nothing in the game uses an operating-system voice or recognizer.
  The recognizer is a harsher listener than a person on synthetic voices; the human listening
  test (evidence/p1/human-tests) remains the gate.

  Usage: powershell -File tools/asr-check.ps1 -Jobs <jobs.json> -Out <result.json>
  jobs.json: [ { "wav": "...", "expected": "...", "distractors": ["...", ...] }, ... ]
#>
param(
  [Parameter(Mandatory = $true)][string]$Jobs,
  [Parameter(Mandatory = $true)][string]$Out
)
$ErrorActionPreference = 'Stop'
Add-Type -AssemblyName System.Speech
Add-Type -ReferencedAssemblies System.Speech -TypeDefinition @'
using System;
using System.Collections.Generic;
using System.Globalization;
using System.Linq;
using System.Speech.Recognition;

public static class EchoesAsr {
  static readonly CultureInfo Culture = new CultureInfo("en-US");

  public static string Dictate(string wav) {
    using (var e = new SpeechRecognitionEngine(Culture)) {
      e.LoadGrammar(new DictationGrammar());
      e.SetInputToWaveFile(wav);
      e.InitialSilenceTimeout = TimeSpan.FromSeconds(5);
      e.BabbleTimeout = TimeSpan.FromSeconds(10);
      e.EndSilenceTimeout = TimeSpan.FromSeconds(1.2);
      var parts = new List<string>();
      while (true) {
        RecognitionResult r;
        try { r = e.Recognize(); } catch (InvalidOperationException) { break; }
        if (r == null) break;
        parts.Add(r.Text);
      }
      return string.Join(" ", parts).Trim();
    }
  }

  /* Ranks the choices; accepted or rejected, the best hypothesis is reported. */
  public static string[] Closed(string wav, string[] choices) {
    using (var e = new SpeechRecognitionEngine(Culture)) {
      var gb = new GrammarBuilder(new Choices(choices)) { Culture = Culture };
      e.LoadGrammar(new Grammar(gb));
      e.SetInputToWaveFile(wav);
      e.InitialSilenceTimeout = TimeSpan.FromSeconds(5);
      RecognitionResult best = null;
      e.SpeechRecognized += (s, a) => { best = a.Result; };
      e.SpeechRecognitionRejected += (s, a) => { if (best == null) best = a.Result; };
      try { e.Recognize(); } catch (InvalidOperationException) { }
      if (best == null) return new string[] { "", "0", "", "0" };
      var alts = best.Alternates.OrderByDescending(x => x.Confidence).ToList();
      string firstText = alts.Count > 0 ? alts[0].Text : best.Text;
      float firstConf = alts.Count > 0 ? alts[0].Confidence : best.Confidence;
      string second = alts.Count > 1 ? alts[1].Text : "";
      float secondConf = alts.Count > 1 ? alts[1].Confidence : 0f;
      return new string[] { firstText, firstConf.ToString("0.000", CultureInfo.InvariantCulture), second, secondConf.ToString("0.000", CultureInfo.InvariantCulture) };
    }
  }
}
'@

function Normalize-Words([string]$s) {
  return ($s.ToLowerInvariant() -replace "[^a-z' ]", ' ' -split '\s+' | Where-Object { $_ -ne '' })
}
function Clean([string]$s) { return (($s -replace "[^A-Za-z' ]", ' ' -replace '\s+', ' ').Trim()) }

function Score-Words($expected, $heard) {
  $e = @(Normalize-Words $expected); $h = @(Normalize-Words $heard)
  $d = New-Object 'int[,]' ($e.Count + 1), ($h.Count + 1)
  for ($i = 0; $i -le $e.Count; $i++) { $d[$i, 0] = $i }
  for ($j = 0; $j -le $h.Count; $j++) { $d[0, $j] = $j }
  for ($i = 1; $i -le $e.Count; $i++) {
    for ($j = 1; $j -le $h.Count; $j++) {
      $cost = if ($e[$i - 1] -eq $h[$j - 1]) { 0 } else { 1 }
      $im = $i - 1; $jm = $j - 1
      $best = $d[$im, $j] + 1
      $ins = $d[$i, $jm] + 1
      $sub = $d[$im, $jm] + $cost
      if ($ins -lt $best) { $best = $ins }
      if ($sub -lt $best) { $best = $sub }
      $d[$i, $j] = $best
    }
  }
  $ec = $e.Count; $hc = $h.Count
  $errors = $d[$ec, $hc]
  return [Math]::Max(0.0, 1.0 - [double]$errors / [Math]::Max(1, $ec))
}

$results = @()
foreach ($job in (Get-Content -Raw $Jobs | ConvertFrom-Json)) {
  $wav = (Resolve-Path $job.wav).Path
  $heard = [EchoesAsr]::Dictate($wav)
  $choices = @((Clean $job.expected)) + @($job.distractors | ForEach-Object { Clean $_ })
  $closed = [EchoesAsr]::Closed($wav, [string[]]$choices)
  $results += [pscustomobject]@{
    wav = $job.wav
    expected = $job.expected
    dictation = $heard
    dictationWordAccuracy = [Math]::Round((Score-Words $job.expected $heard), 3)
    closedSetPick = $closed[0]
    closedSetCorrect = ($closed[0] -eq (Clean $job.expected))
    closedSetConfidence = [double]$closed[1]
    closedSetRunnerUp = $closed[2]
    closedSetRunnerUpConfidence = [double]$closed[3]
    closedSetSize = $choices.Count
  }
}
$results | ConvertTo-Json -Depth 4 | Set-Content -Encoding utf8 $Out
$results | Format-Table -AutoSize @{n='file';e={Split-Path $_.wav -Leaf}}, dictationWordAccuracy, closedSetCorrect, closedSetConfidence, closedSetPick, dictation | Out-String -Width 250
