[Console]::OutputEncoding=[System.Text.Encoding]::UTF8
Add-Type -AssemblyName System.Speech
$jobs=@(
@("first","Павел","Бакен семь, я катер. До прилива один рейс. Щит в ремонтной, за вагоном. Дай ток."),
@("diary","Ирина","Четыре семнадцать. Состав семьсот тринадцать повис над рекой. Я отключила Бакен. Резонаторы идут на гул."),
@("power","Ирина","Внимание. Питание восстановлено. Разблокировка шлюза."),
@("after","Павел","Ну и шуму ты наделал. Во двор, живо! Вдоль жёлтой трубы до воды."),
@("pier","Павел","Я у моста. Дай гудок с причала."),
@("end","Павел","Вижу огонь, седьмой. Иду к тебе. Держись."),
@("dive","Павел","Они внизу! Не стой на месте!"),
@("echo","Ирина","Последняя электричка отправляется с первого пути. Осторожно. Двери закрываются.")
)
$speaker=New-Object System.Speech.Synthesis.SpeechSynthesizer
foreach($j in $jobs){
    $v=if($j[1] -eq 'Павел'){'Microsoft Pavel'}else{'Microsoft Irina Desktop'}
    $speaker.SelectVoice($v)
    $speaker.Rate=1
    $speaker.SetOutputToWaveFile((Join-Path $PSScriptRoot ("VoiceSources\"+$j[0]+".wav")))
    $speaker.Speak($j[2])
    $speaker.SetOutputToNull()
}
$speaker.Dispose()
