"""Write wiki/FRONTLINE_Wiki_Images.bat: a double-click Windows uploader for the
images, videos, theme and navigation, which Fandom refuses from cloud servers.

It needs nothing installed (Windows PowerShell 5.1 is built in). The bot password
is typed on the user's own computer and never stored. build.py runs this at the end.
"""
import base64
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))

PS = r"""
$ErrorActionPreference = 'Stop'
[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
Add-Type -AssemblyName System.Net.Http
$Api = 'https://frontline-ares-rift.fandom.com/api.php'
$Data = [Text.Encoding]::UTF8.GetString([Convert]::FromBase64String('__PAYLOAD__')) | ConvertFrom-Json

Write-Host ''
Write-Host '  FRONTLINE: Ares Rift wiki - images, videos and theme' -ForegroundColor Yellow
Write-Host '  -----------------------------------------------------'
Write-Host ''

$handler = New-Object System.Net.Http.HttpClientHandler
$handler.CookieContainer = New-Object System.Net.CookieContainer
$http = New-Object System.Net.Http.HttpClient($handler)
$http.Timeout = [TimeSpan]::FromMinutes(5)
$http.DefaultRequestHeaders.UserAgent.ParseAdd('FrontlineWikiSync/1.0 (Windows uploader)')

function Enc($s) { return [Uri]::EscapeDataString([string]$s) }

function Api-Get($params) {
  $q = ($params.GetEnumerator() | ForEach-Object { (Enc $_.Key) + '=' + (Enc $_.Value) }) -join '&'
  for ($i = 0; $i -lt 6; $i++) {
    $r = $http.GetAsync("$($Api)?$q&format=json&formatversion=2").Result
    if ($r.IsSuccessStatusCode) { return ($r.Content.ReadAsStringAsync().Result | ConvertFrom-Json) }
    Start-Sleep -Seconds (3 * ($i + 1))
  }
  throw "The wiki did not answer ($($r.StatusCode))."
}

function Field($name, $value) {
  $c = New-Object System.Net.Http.StringContent([string]$value, [Text.Encoding]::UTF8)
  $c.Headers.ContentType = $null
  $d = New-Object System.Net.Http.Headers.ContentDispositionHeaderValue('form-data')
  $d.Name = '"' + $name + '"'
  $c.Headers.ContentDisposition = $d
  return $c
}

function Api-Post($params, $fileName, $bytes) {
  for ($i = 0; $i -lt 8; $i++) {
    if (-not $bytes) {
      $form = New-Object 'System.Collections.Generic.List[System.Collections.Generic.KeyValuePair[string,string]]'
      foreach ($k in $params.Keys) { $form.Add((New-Object 'System.Collections.Generic.KeyValuePair[string,string]' -ArgumentList $k, ([string]$params[$k]))) }
      $form.Add((New-Object 'System.Collections.Generic.KeyValuePair[string,string]' -ArgumentList 'format', 'json'))
      $form.Add((New-Object 'System.Collections.Generic.KeyValuePair[string,string]' -ArgumentList 'formatversion', '2'))
      $mp = New-Object System.Net.Http.FormUrlEncodedContent(, $form)
    } else {
      $mp = New-Object System.Net.Http.MultipartFormDataContent
      foreach ($k in $params.Keys) { $mp.Add((Field $k $params[$k])) }
      $mp.Add((Field 'format' 'json')); $mp.Add((Field 'formatversion' '2'))
      $bc = New-Object System.Net.Http.ByteArrayContent(, $bytes)
      $bc.Headers.ContentType = [System.Net.Http.Headers.MediaTypeHeaderValue]::Parse('application/octet-stream')
      $d = New-Object System.Net.Http.Headers.ContentDispositionHeaderValue('form-data')
      $d.Name = '"file"'; $d.FileName = '"' + $fileName + '"'
      $bc.Headers.ContentDisposition = $d
      $mp.Add($bc)
    }
    $r = $http.PostAsync($Api, $mp).Result
    $body = $r.Content.ReadAsStringAsync().Result
    if (-not $r.IsSuccessStatusCode) {
      if ([int]$r.StatusCode -eq 403) { return @{ error = @{ code = 'http403'; info = 'Blocked by the wiki firewall' } } }
      Start-Sleep -Seconds (3 * ($i + 1)); continue
    }
    $j = $body | ConvertFrom-Json
    if ($j.error -and ($j.error.code -eq 'ratelimited' -or $j.error.code -eq 'maxlag')) {
      Write-Host '    (the wiki asked us to slow down, waiting...)' -ForegroundColor DarkGray
      Start-Sleep -Seconds (10 * ($i + 1)); continue
    }
    return $j
  }
  return @{ error = @{ code = 'retries'; info = 'Gave up after several tries' } }
}

$user = Read-Host '  Bot username [EndearingOpossum504@Claude]'
if (-not $user) { $user = 'EndearingOpossum504@Claude' }
$sec = Read-Host '  Bot password (from Special:BotPasswords)' -AsSecureString
$pass = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($sec))

$tok = (Api-Get @{ action = 'query'; meta = 'tokens'; type = 'login' }).query.tokens.logintoken
$login = Api-Post @{ action = 'login'; lgname = $user; lgpassword = $pass; lgtoken = $tok }
$pass = $null
if ($login.login.result -ne 'Success') {
  Write-Host ''
  if ($login.error) { Write-Host "  The wiki refused the connection: $($login.error.info). Try another network (e.g. home Wi-Fi instead of a VPN)." -ForegroundColor Red }
  else { Write-Host '  Login failed. Check the bot name (it is case-sensitive, e.g. @Claude) and the password.' -ForegroundColor Red }
  return
}
$csrf = (Api-Get @{ action = 'query'; meta = 'tokens' }).query.tokens.csrftoken
$rights = (Api-Get @{ action = 'query'; meta = 'userinfo'; uiprop = 'rights' }).query.userinfo.rights
Write-Host "  Logged in as $user" -ForegroundColor Green

# 1. Which files are missing?
$names = @($Data.images | ForEach-Object { $_.name })
$have = @{}
for ($i = 0; $i -lt $names.Count; $i += 40) {
  $batch = $names[$i..([Math]::Min($i + 39, $names.Count - 1))]
  $res = Api-Get @{ action = 'query'; prop = 'imageinfo'; titles = (($batch | ForEach-Object { 'File:' + $_ }) -join '|') }
  foreach ($p in $res.query.pages) { if (-not $p.missing -and $p.imageinfo) { $have[($p.title.Substring(5) -replace '_', ' ').ToLower()] = $true } }
}
$todo = @($Data.images | Where-Object { -not $have[($_.name -replace '_', ' ').ToLower()] })
Write-Host "  Files: $($names.Count) in total, $($names.Count - $todo.Count) already on the wiki, $($todo.Count) to upload"
Write-Host ''

# 2. Upload them
$ok = 0; $failed = @()
$n = 0
foreach ($img in $todo) {
  $n++
  Write-Progress -Activity 'Uploading images and videos' -Status "$n of $($todo.Count): $($img.name)" -PercentComplete (100 * $n / [Math]::Max(1, $todo.Count))
  try {
    $bytes = $http.GetByteArrayAsync($img.url).Result
    $res = Api-Post @{ action = 'upload'; filename = $img.name; ignorewarnings = '1'; token = $csrf;
                       comment = 'From the official FRONTLINE website'; text = "From the official FRONTLINE website: $($img.url)`n`n[[Category:Images from the official site]]" } $img.name $bytes
    if ($res.upload.result -eq 'Success') { $ok++ } else { $failed += "$($img.name): $($res.error.info)" }
  } catch { $failed += "$($img.name): $($_.Exception.Message)" }
}
Write-Progress -Activity 'Uploading images and videos' -Completed
Write-Host "  Uploaded $ok files." -ForegroundColor Green
if ($failed.Count) {
  Write-Host "  $($failed.Count) files failed:" -ForegroundColor Red
  $failed | Select-Object -First 15 | ForEach-Object { Write-Host "    $_" }
  if ($failed.Count) { Write-Host '  Run this file again to retry them.' }
}

# 3. Theme and top navigation (needs the MediaWiki-namespace grant)
Write-Host ''
if ($rights -contains 'editinterface') {
  foreach ($pg in $Data.interface) {
    $r = Api-Post @{ action = 'edit'; title = $pg.title; text = $pg.text; summary = 'FRONTLINE theme (wiki/build.py)'; token = $csrf }
    if ($r.edit.result -eq 'Success') { Write-Host "  Updated $($pg.title)" -ForegroundColor Green } else { Write-Host "  $($pg.title): $($r.error.info)" -ForegroundColor Red }
  }
} else {
  Write-Host '  Theme and top menu skipped: on Special:BotPasswords, edit the bot and tick' -ForegroundColor Yellow
  Write-Host '  "Edit the MediaWiki namespace and sitewide/user JSON", then run this file again.' -ForegroundColor Yellow
}

# 4. Refresh the pages so the new images show up right away
Write-Host ''
Write-Host '  Refreshing pages...'
$titles = @($Data.pages)
for ($i = 0; $i -lt $titles.Count; $i += 20) {
  $batch = $titles[$i..([Math]::Min($i + 19, $titles.Count - 1))]
  $null = Api-Post @{ action = 'purge'; forcelinkupdate = '1'; titles = ($batch -join '|') }
}
Write-Host ''
Write-Host '  Done! Open https://frontline-ares-rift.fandom.com' -ForegroundColor Green
Write-Host '  Then reset the bot password on Special:BotPasswords.'
"""

BAT_HEAD = """<# :
@echo off
title FRONTLINE wiki - images, videos and theme
powershell -NoProfile -ExecutionPolicy Bypass -Command "Invoke-Expression ([IO.File]::ReadAllText('%~f0'))"
echo.
pause
exit /b
#>
"""


def write(manifest, pages):
    payload = {
        "images": [{"name": n, "url": u} for n, u in manifest["images"].items()],
        "interface": [{"title": t, "text": pages[t]} for t in pages if t.startswith("MediaWiki:")],
        "pages": [t if t != "Main Page" else "Frontline: Ares Rift Wiki" for t in pages
                  if not t.startswith(("MediaWiki:", "Template:")) and not pages[t].startswith("#REDIRECT")],
    }
    b64 = base64.b64encode(json.dumps(payload, ensure_ascii=False).encode("utf-8")).decode("ascii")
    script = BAT_HEAD + PS.replace("__PAYLOAD__", b64)
    path = os.path.join(HERE, "FRONTLINE_Wiki_Images.bat")
    with open(path, "w", encoding="ascii", newline="\r\n") as f:
        f.write(script)
    return path
