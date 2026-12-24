$ErrorActionPreference='Stop'
$root=Split-Path -Parent $PSScriptRoot
$settings=Get-ChildItem -LiteralPath (Join-Path $root 'Source/materials'), (Join-Path $root 'Source/graphics') -Filter '*.png.import' -Recurse
foreach($file in $settings){
    $before=[IO.File]::ReadAllText($file.FullName)
    $text=$before.Replace('mipmaps/generate=false','mipmaps/generate=true').Replace('detect_3d/compress_to=1','detect_3d/compress_to=0').Replace('process/fix_alpha_border=true','process/fix_alpha_border=false')
    if($file.Name -match 'leaf|botan|crown|grass|autumn|climber|twig|^(stone|steel|wood)\d'){
        $text=$text.Replace('process/fix_alpha_border=false','process/fix_alpha_border=true')
    }
    if($text -ne $before){[IO.File]::WriteAllText($file.FullName,$text,[Text.UTF8Encoding]::new($false))}
}
