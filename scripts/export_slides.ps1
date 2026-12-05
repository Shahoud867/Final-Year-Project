# Export the slides with PowerPoint itself: PDF, backup video and a playback check. Windows with PowerPoint 2016 or later.
#
#   python scripts/build_slides.py --video-deck $env:TEMP\granite-video-deck.pptx
#   powershell -ExecutionPolicy Bypass -File scripts/export_slides.ps1 -VideoDeck $env:TEMP\granite-video-deck.pptx
#
# The video deck is the same deck with its clicks placed at the pace of the speaker script, so the video runs for the length of
# the talk and can be spoken over if the presentation laptop fails.
param(
  [string]$Deck = (Join-Path $PSScriptRoot "..\deliverables\stage-2-fyp1-final\granite_slides_fyp1-final_draft.pptx"),
  [string]$VideoDeck = "",
  [string]$PngFolder = ""
)
$ErrorActionPreference = "Stop"
$final = [IO.Path]::ChangeExtension((Resolve-Path $Deck).Path, $null).TrimEnd(".")
# Work on a local copy: inside a synced OneDrive folder PowerPoint opens the cloud file and keeps it locked.
$work = Join-Path ([IO.Path]::GetTempPath()) "granite-slides-export"
New-Item -ItemType Directory -Force $work | Out-Null
$base = Join-Path $work "deck"
Copy-Item "$final.pptx" "$base.pptx" -Force
$Deck = "$base.pptx"
$app = New-Object -ComObject PowerPoint.Application
try {
  $p = $app.Presentations.Open($Deck, -1, 0, 0)
  $p.SaveCopyAs("$base.pdf", 32)
  Copy-Item "$base.pdf" "$final.pdf" -Force
  "PDF: $final.pdf"
  if ($PngFolder) {
    New-Item -ItemType Directory -Force $PngFolder | Out-Null
    foreach ($s in $p.Slides) { $s.Export((Join-Path $PngFolder ("p{0:d2}.png" -f $s.SlideIndex)), "PNG", 1600, 900) }
  }
  $p.Close()

  # Run the slide show in a window and press "next" from the first slide to the last. PowerPoint reports the clicks of a slide
  # only after its transition has finished, and refuses calls while it is busy, hence the waits and the retry.
  function Invoke-Retry([scriptblock]$Call) {
    for ($try = 0; $try -lt 40; $try++) { try { return & $Call } catch { Start-Sleep -Milliseconds 250 } }
    throw "PowerPoint did not answer"
  }
  $p = Invoke-Retry { $app.Presentations.Open($Deck, -1, 0, -1) }
  $total = $p.Slides.Count
  $p.SlideShowSettings.ShowType = 2
  $null = $p.SlideShowSettings.Run()
  Start-Sleep -Seconds 4
  $view = Invoke-Retry { $p.SlideShowWindow.View }
  $bad = 0
  for ($k = 1; $k -le $total; $k++) {
    # Length of the opening and of each click, read from the timeline. A click while an effect is still running only finishes it.
    $length = @(0.0)
    foreach ($fx in $p.Slides($k).TimeLine.MainSequence) {
      if ($fx.Timing.TriggerType -eq 1) { $length += 0.0 }
      $end = $fx.Timing.TriggerDelayTime + $fx.Timing.Duration
      if ($end -gt $length[-1]) { $length[-1] = $end }
    }
    Start-Sleep -Milliseconds (1200 + 1000 * $length[0])
    $want = $length.Count - 1
    $on = Invoke-Retry { $view.Slide.SlideIndex }
    $have = Invoke-Retry { $view.GetClickCount() }
    for ($i = 1; $i -le $want; $i++) { Invoke-Retry { $view.Next() }; Start-Sleep -Milliseconds (600 + 1000 * $length[$i]) }
    $still = Invoke-Retry { $view.Slide.SlideIndex }
    $ok = ($on -eq $k) -and ($still -eq $k) -and ($have -eq $want)
    if (-not $ok) { $bad++ }
    "slide {0}: shown {1}, clicks {2} of {3} expected, after the last click on slide {4}: {5}" -f $k, $on, $have, $want, $still, $(if ($ok) { "ok" } else { "CHECK" })
    if ($k -lt $total) { Invoke-Retry { $view.Next() } }
  }
  "slide show check: $bad problem(s)"
  Invoke-Retry { $view.Exit() }
  $p.Saved = -1
  $p.Close()

  if ($VideoDeck) {
    $v = $app.Presentations.Open((Resolve-Path $VideoDeck).Path, -1, 0, 0)
    $v.CreateVideo("$base.mp4", $true, 5, 1080, 30, 60)
    while ($v.CreateVideoStatus -eq 1 -or $v.CreateVideoStatus -eq 2) { Start-Sleep -Seconds 3 }
    "Video status {0} (3 = done)" -f $v.CreateVideoStatus
    $v.Close()
    Copy-Item "$base.mp4" "$final.mp4" -Force
    "Video: $final.mp4"
  }
} finally {
  if ($app.Presentations.Count -eq 0) { $app.Quit() }
}
