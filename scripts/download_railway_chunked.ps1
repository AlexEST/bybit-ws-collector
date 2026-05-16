param(
    [string]$RemotePath,
    [string]$LocalPath,
    [int]$ExpectedSize,
    [int]$ChunkMB = 8,
    [int]$MaxRetriesPerChunk = 3
)

if (Test-Path $LocalPath) { Remove-Item $LocalPath }
$chunks = [int][Math]::Ceiling($ExpectedSize / ($ChunkMB * 1MB))
Write-Output "Downloading $RemotePath -> $LocalPath in $chunks chunks of $ChunkMB MB"
$buffer = New-Object System.Collections.ArrayList
for ($i = 0; $i -lt $chunks; $i++) {
    $attempt = 0
    while ($attempt -lt $MaxRetriesPerChunk) {
        $attempt++
        try {
            $cmd = "dd if=$RemotePath bs=${ChunkMB}M count=1 skip=$i 2>/dev/null | base64 -w0"
            $b64 = railway ssh "$cmd"
            if (-not $b64 -or $b64.Length -eq 0) {
                throw "empty chunk $i (attempt $attempt)"
            }
            $bytes = [Convert]::FromBase64String($b64)
            [void]$buffer.Add($bytes)
            Write-Output "chunk $i ok (attempt $attempt, $($bytes.Length) bytes)"
            break
        } catch {
            Write-Output "chunk $i FAILED (attempt $attempt): $_"
            Start-Sleep -Seconds 5
            if ($attempt -ge $MaxRetriesPerChunk) {
                throw "chunk $i failed after $MaxRetriesPerChunk attempts"
            }
        }
    }
}
$total_bytes = ($buffer | ForEach-Object { $_.Length } | Measure-Object -Sum).Sum
Write-Output "Concatenating $($buffer.Count) chunks, $total_bytes bytes total"
$out = New-Object byte[] $total_bytes
$offset = 0
foreach ($chunk in $buffer) {
    [Buffer]::BlockCopy($chunk, 0, $out, $offset, $chunk.Length)
    $offset += $chunk.Length
}
[IO.File]::WriteAllBytes($LocalPath, $out)
$local_size = (Get-Item $LocalPath).Length
Write-Output "done: local=$local_size expected=$ExpectedSize match=$($local_size -eq $ExpectedSize)"
