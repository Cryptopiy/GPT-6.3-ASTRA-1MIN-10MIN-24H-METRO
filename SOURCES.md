# Исходники игр / Game sources

[English build instructions](README.en.md#source-and-builds) · [Low Tide voice script](02-1h-Persistent/Tools/voice.en.json) · [Last Ferry source glossary and voice scripts](03-24h-Persistent/Tools/ENGLISH.md)

Чтобы поиграть, выберите [готовую игру](README.md) в таблице. Для редактирования скачайте **Code → Download ZIP** с ветки **main** и распакуйте в короткий путь. Например, в `C:\Games\Dev`. Сохраните структуру каталогов.

To play, use the [game downloads](README.md). To edit the games, choose **Code → Download ZIP** on **main** and extract to a short path such as `C:\Games\Dev`. Keep the folder structure intact.

| Проект / Project | Код и ресурсы / Code and data | Дополнительно / Extras |
|---|---|---|
| [01-10min-Persistent](01-10min-Persistent/) | [Godot 4.7.2](01-10min-Persistent/Source/) | [Tools](01-10min-Persistent/Tools/) |
| [02-1h-Persistent](02-1h-Persistent/) | [Godot 4.7.2](02-1h-Persistent/Source/) | [Tools](02-1h-Persistent/Tools/) |
| [03-24h-Persistent](03-24h-Persistent/) | [Godot 4.7.2](03-24h-Persistent/Source/) | [Tools](03-24h-Persistent/Tools/) |

## Как открыть проект

Во всех трёх папках есть готовый проект с выбором языка. Импортируйте **Source/project.godot** в Godot 4.7.2 и нажмите **F5**. Для сборки установите шаблоны экспорта той же версии и выберите **Windows Desktop**. Исполняемый файл сохраните вне Source.

В **Tools** лежат скрипты подготовки ресурсов. В версии на 24 часа каталог **Tools/art** содержит 91 редактируемый файл Blender. Игра уже использует подготовленные модели. Для обычного запуска повторять генерацию не нужно.

## Opening a project

Each of the three games includes the language selection screen. Import **Source/project.godot** in Godot 4.7.2 and press **F5**. To build, install the matching export templates, choose **Windows Desktop** and export outside Source.

**Tools** contains asset preparation scripts. The 24-hour project includes 91 editable Blender files in **Tools/art**. The ready-to-use models are included, so you can run the games without regenerating them.

## Материалы / Assets

Вспомогательные скрипты генерации могут требовать Python, Blender, исходные наборы сторонних авторов или дополнительные библиотеки. Готовые ресурсы уже лежат в проектах. Личные настройки, кэш и журналы в комплект не входят. [Лицензия](LICENSE) и условия сторонних авторов сохраняются.

Optional generation tools may need Python, Blender, original third-party datasets or additional libraries. The projects include the prepared assets. Personal settings, caches and logs are excluded. See the [license](LICENSE) and the third-party notices.
