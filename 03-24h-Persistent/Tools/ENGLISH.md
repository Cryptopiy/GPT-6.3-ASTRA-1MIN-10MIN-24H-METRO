# Last Ferry · English source notes

[Player guide](../../README.en.md) · [Signs, maps and documents](../FIELD-GUIDE.en.md) · [Godot source](../Source/) · [Art tools](art/)

## Voice recordings

The English files translate the scripts and performance directions for Nadya. They preserve the original take numbers, array order and recording settings. The directions describe how the Russian audio was made. The game plays the original WAV files with English subtitles when you choose English.

| Take | Original notes | English translation | Clips used |
|---|---|---|---|
| n02 | [Source](speech/n02.json) | [English](speech/en/n02.json) | Call, station, smoke |
| n03 | [Source](speech/n03.json) | [English](speech/en/n03.json) | Hand |
| n04_2 | [Source](speech/n04_2.json) | [English](speech/en/n04_2.json) | Warning and reply |
| n05_4 | [Source](speech/n05_4.json) | [English](speech/en/n05_4.json) | Safe on board |

The [cut list](speech/cuts.json) pairs each sound with its take and time ranges. In n03, the accent marks in Зато́н and моста́ indicate stress for the voice model. The two takes n02 and n03 share the same dialogue. The [English transcript](../FIELD-GUIDE.en.md#nadya-on-the-radio-and-the-pier) follows the final sequence.

## Packaging

The [portable instructions](README.portable.txt) belong to the separate EXE and PCK archive produced by [ship.py](ship.py). The [public downloads](../../README.en.md) each use a single EXE with the game data embedded.

## Names in the source

The language selector sets the locale before opening the level. [MetroText.t](../Source/metro_text.gd) selects the Russian or English string at runtime. The [art scripts](art/) print Russian lettering onto the original props. Use the [field guide](../FIELD-GUIDE.en.md) to look up that lettering by location.

| Russian | English |
|---|---|
| ЗАТОН · Последний рейс | Zaton: Last Ferry |
| Лоцман · Бурун · Боцман | Pilot · Breaker · Bosun |
| Пап… Давай руку. · Успели. | Dad… Give me your hand. · We made it. |

The editor and tests use the original names as identifiers. The table gives the English meaning of each name or prefix. Keep the Cyrillic suffix in keys such as `address17а` when looking up an existing asset.

| Source file | Russian | English |
|---|---|---|
| [aperture.gd](../Source/aperture.gd) | Пролом | Breach |
| [bell_buoy.gd](../Source/bell_buoy.gd) | Бакен № 3 | Buoy 3 |
| [booking.gd](../Source/booking.gd) | Билетные кассы · Скамья · Багаж № 65 · Журавлик · Касса · Справочная · Малые часы · От сквозняка | Ticket offices · Bench · Bag 65 · Paper crane · Ticket window · Information desk · Small clock · Draft movement |
| [boulevard.gd](../Source/boulevard.gd) | Городские сети | Utility lines |
| [breakwater.gd](../Source/breakwater.gd) | Отслужившие сваи | Disused piles |
| [briar.gd](../Source/briar.gd) | Шиповник и сухоцвет | Wild roses and dried flowers |
| [bus_lamp.gd](../Source/bus_lamp.gd) | Салон | Passenger compartment |
| [city_trees.gd](../Source/city_trees.gd) | Аллеи | Tree-lined paths |
| [coach.gd](../Source/coach.gd) | Санитарный поезд 03-017 | Medical train 03-017 |
| [concourse.gd](../Source/concourse.gd) | Галерея касс · Мокрый терраццо | Ticket hall · Wet terrazzo |
| [exhaust.gd](../Source/exhaust.gd) | Выхлоп | Exhaust |
| [flooded_rail.gd](../Source/flooded_rail.gd) | Электропоезд № 47 | Electric train 47 |
| [foyer.gd](../Source/foyer.gd) | Парадная | Entrance hall |
| [gallery.gd](../Source/gallery.gd) | Сварная решётка | Welded grating |
| [harbor.gd](../Source/harbor.gd) | Промышленная сторона | Industrial bank |
| [heatmain.gd](../Source/heatmain.gd) | Теплотрасса | District heating main |
| [housing.gd](../Source/housing.gd) | 16б · Котельная · 17а · Дом | 16B · Boiler house · 17A · Building |
| [keeper.gd](../Source/keeper.gd) | Плащ и сапоги | Raincoat and boots |
| [keepers.gd](../Source/keepers.gd) | Ответ | Reply |
| [landing_steps.gd](../Source/landing_steps.gd) | Сходни · Выдвижная рама | Gangway · Sliding frame |
| [lantern.gd](../Source/lantern.gd) | Светильник | Light fixture |
| [lastochka.gd](../Source/lastochka.gd) | Ласточка · Тамбур · Ручка · Прожектор | Lastochka (Swallow) · Vestibule · Handle · Searchlight |
| [leaffall.gd](../Source/leaffall.gd) | Листопад | Falling leaves |
| [manometer.gd](../Source/manometer.gd) | Шкала · Стекло | Dial · Glass |
| [migration.gd](../Source/migration.gd) | Журавли · Птенец · Серый журавль | Cranes · Chick · Common crane |
| [nadya.gd](../Source/nadya.gd) | Надя · Голова | Nadya · Head |
| [pair.gd](../Source/pair.gd) | Кабель | Cable |
| [paper_swifts.gd](../Source/paper_swifts.gd) | Письмо · Билет | Letter · Ticket |
| [pennant.gd](../Source/pennant.gd) | Полотнище | Flag cloth |
| [penumbra.gd](../Source/penumbra.gd) | Тень | Shadow |
| [player.gd](../Source/player.gd) | Смотритель | Station keeper |
| [pontoon.gd](../Source/pontoon.gd) | Третий причал · Наносы | Pier 3 · Drift debris |
| [pressure.gd](../Source/pressure.gd) | Маховик | Valve wheel |
| [promise.gd](../Source/promise.gd) | Папе | To Dad |
| [prop_wash.gd](../Source/prop_wash.gd) | Кильватер | Wake |
| [quay.gd](../Source/quay.gd) | Пристанская набережная · Причальный фонарь · Листья на набережной | Pier embankment · Pier lamp · Leaves on the embankment |
| [rain_mirror.gd](../Source/rain_mirror.gd) | Отражения на улице | Street reflections |
| [red_signal.gd](../Source/red_signal.gd) | Красная звезда · Ракета · Дым на ветру | Red star · Flare · Windblown smoke |
| [red_tie.gd](../Source/red_tie.gd) | Лента | Ribbon |
| [reedbeds.gd](../Source/reedbeds.gd) | Тростник и рогоз | Reeds and cattails |
| [resonator.gd](../Source/resonator.gd) | Подсветка складок | Throat fold lighting |
| [river_mirror.gd](../Source/river_mirror.gd) | Отражение на реке | River reflection |
| [roadbed.gd](../Source/roadbed.gd) | Улицы · Улица после дождя · Полотно | Streets · Street after rain · Road surface |
| [shallows.gd](../Source/shallows.gd) | Затопленный путь | Flooded track |
| [signal_post.gd](../Source/signal_post.gd) | Красный сигнал · Рукоять · Крышка | Red signal · Lever · Cover |
| [spittle.gd](../Source/spittle.gd) | Влага | Moisture |
| [sward.gd](../Source/sward.gd) | Заросли | Undergrowth |
| [terminal.gd](../Source/terminal.gd) | На площади · У пристани | In the square · By the pier |
| [trolley.gd](../Source/trolley.gd) | Номер 705 · Номер 712 | Vehicle 705 · Vehicle 712 |
| [uplands.gd](../Source/uplands.gd) | Высокий берег | High bank |
| [viaduct.gd](../Source/viaduct.gd) | Старый железнодорожный мост · Мост | Old railway bridge · Bridge |
| [water.gd](../Source/water.gd) | Вода в затоне | Backwater |
| [water_mist.gd](../Source/water_mist.gd) | Позёмка над водой | Low mist over the water |
| [whitewater.gd](../Source/whitewater.gd) | Всплески на мелководье | Splashes in the shallows |
| [world.gd](../Source/world.gd) | Станция · Затонская набережная · Причал | Station · Zaton Embankment · Pier |
| [wrecks.gd](../Source/wrecks.gd) | ЗТ | ZT vehicle prefix |

## Russian strings in tests

The Russian regression tests match words or fragments from the prompts. The English UI uses the corresponding action in context.

| Match | Meaning |
|---|---|
| Дойдите до причала у моста | Reach the pier by the bridge |
| Пройдите через ворота справа в конце галереи | Take the gate on the right at the end of the gallery |
| Подайте красный сигнал на конце настила | Fire the red flare at the end of the dock |
| норме · аптечка · аптечкой | At full health · Medkit · Use the medkit |
| рубильник · красный сигнал · трап | Main switch · Red flare · Gangway |
| Сменить · Удар · V Удар оружием | Switch · Strike · V for a melee strike |
| лист · ручку · Оторвать | Waybill · Handle · Tear off |
| Развернуть · Положить · сигнал | Unfold · Put back · Signal |
