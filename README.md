# Драконы для Minecraft

Два своих дракона для мода Useless Reptile (Minecraft 26.1.2, Fabric). Они нарисованы **кодом**: меняешь числа в тексте, запускаешь одну команду и видишь результат на картинке. Рисовать руками и открывать Blender не нужно.

| Имя в проекте | Кто это |
|---|---|
| `violet` | фиолетовый, гладкий, с кошачьим телом и большим плавником на хвосте |
| `ember` | большой чёрный с лавой в трещинах и оранжевыми крыльями |

![Оба дракона](previews/dragons_sheet_v4.png)

Видео с движениями: [фиолетовый](previews/dragon_violet_moves_v4.mp4), [огненный](previews/dragon_orange_moves_v4.mp4).

## Установка (один раз, Windows)

1. Поставить программы. В PowerShell, по одной строке:
   ```powershell
   winget install Git.Git
   winget install Python.Python.3.12
   winget install BlenderFoundation.Blender
   winget install Gyan.FFmpeg
   ```
   Blender проверен версии 5.3. FFmpeg нужен только для видео.
2. Закрыть PowerShell, открыть заново, скачать проект и зайти в папку:
   ```powershell
   git clone https://github.com/plutoniy2033-svg/dragons C:\dragons
   cd C:\dragons
   python -m pip install -r requirements.txt
   ```
3. Проверить:
   ```powershell
   python dragons.py check
   ```
   Должно закончиться словами «ВСЁ ГОТОВО».

Мод Useless Reptile должен стоять в обычной папке игры: из него берутся скелет и часть движений. Если мод или Blender лежат в другом месте, создай рядом с README файл `settings.json`:

```json
{"mod": "D:/игра/mods/useless-reptile-0.15.1+26.1.2.jar", "blender": "D:/Blender/blender.exe"}
```

## Команды

| Команда | Что делает | Где результат |
|---|---|---|
| `python dragons.py build violet` | пересобирает дракона после правки | `build/_out` |
| `python dragons.py view violet` | картинка с разных сторон | `build/view_violet.png` |
| `python dragons.py film violet` | видео: стоит, идёт, летит, спит | `build/film_violet.mp4` |
| `python dragons.py pack` | файлы для игры | `build/pack` |

Вместо `violet` можно `ember` или `all`. Первая сборка обоих занимает около минуты, правка цвета или движений несколько секунд.

**Обычный круг:** поправить число → `build` → `view` → посмотреть картинку.

## Что где менять

| Хочу изменить | Файл | Что искать |
|---|---|---|
| цвета тела, глаз, когтей | `src/skin.py` | `PAL` |
| светлые облака и звёздочки на шкуре | `src/skin.py` | `if n == "violet"` в `paint` |
| лаву в трещинах | `src/skin.py` | `HOT` и `if n == "ember"` в `paint` |
| рисунок и форму крыльев, плавник хвоста | `src/skin.py` | `wing_panels` |
| голову, уши, глаза фиолетового | `src/drg.py` | `V_head`, `V_jaw` |
| тело, шею, хвост фиолетового | `src/drg.py` | `V_front`, `V_back`, `VN`, `VT` |
| голову, рога, зубы огненного | `src/drg.py` | `E_head`, `E_jaw` |
| тело огненного | `src/drg.py` | `E_front`, `E_back`, `RN`, `RT` |
| длину шеи, хвоста и крыльев | `src/drg.py` | `SK` |
| лапы | `src/drg.py` | `LIMB` (суставы), `limbs4` (форма) |
| походку, осанку, скорость взмахов | `src/anim.py` | `CFG` |
| полёт, парение, пикирование | `src/anim.py` | строки с `air(` |
| размер в игре, здоровье, скорость, урон | `src/build_evo.py` | `KIND` |

Цвет записан тремя числами от 0 до 1: красный, зелёный, синий. `(1, 0, 0)` красный, `(1, 1, 1)` белый.

## Посмотреть в игре

Только в **своём одиночном мире для проб**, созданном с читами. Эта версия моделей в игре ещё не проверялась, так что мелкие сюрпризы возможны.

1. `python dragons.py pack`
2. Папку `build/pack/datapacks/evo_dragons` положить в `.minecraft/saves/<мир>/datapacks`.
3. Файл `build/pack/EvoDragons.zip` положить в `.minecraft/resourcepacks` и включить в настройках.
4. Выйти из мира и зайти снова: драконы читаются только при загрузке.
5. В чате, на открытом месте (в тесноте большой дракон задыхается):
   ```
   /summon uselessreptile:wyvern ~ ~ ~6 {Variant:"evo_violet",PersistenceRequired:1b}
   /attribute @e[type=uselessreptile:wyvern,sort=nearest,limit=1] minecraft:scale base set 1.45
   ```
   Для огненного: `evo_ember` и размер `2.0`.
6. Чтобы полетать, сделать его своим и надеть седло:
   ```
   /data modify entity @e[type=uselessreptile:wyvern,sort=nearest,limit=1] Owner set from entity @s UUID
   /item replace entity @e[type=uselessreptile:wyvern,sort=nearest,limit=1] horse.0 with uselessreptile:dual_saddle
   ```

На общий сервер файлы сама не ставь: туда их ставит Алексей, вместе с бронёй и бэкапом мира.

## Как сохранить и отдать работу

```powershell
git add -A
git commit -m "что изменила"
git push
```

Для `git push` нужен доступ: логин GitHub напиши Алексею. Скачать и менять у себя можно и без него.

Испортить насовсем ничего нельзя: любую прошлую версию можно вернуть. Вернуть файл, как было при последнем сохранении: `git checkout -- src/skin.py`.

## Чего нельзя

- Класть сюда файлы из чужих модов (`.jar`, модели, текстуры, звуки), в том числе из Book of Dragons: там всё запрещено брать без разрешения автора. Рисуем своё.
- Класть сюда личное: репозиторий открытый, его видят все. Пароли, ключи, личные фото и адрес сервера не добавлять.
