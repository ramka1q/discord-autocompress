#!/usr/bin/env python3
"""
changelog.py — версія програми та список змін по версіях.
З нього беруться: номер і дата версії в меню, вікно «Що нового» (показується
один раз після оновлення) і вкладка «Що нового». Нова версія = новий запис ЗВЕРХУ
списку CHANGES. tab — вкладка меню, яку відкриває кнопка «Показати» (None — без кнопки).
replaced — версія, яка замінила це оновлення кращим рішенням: такий запис не показується серед
звичайних змін, а йде у вкладку «Невдалі оновлення».
Тільки стандартна бібліотека.
"""

REPO_URL = "https://github.com/ramka1q/discord-autocompress"

CHANGES = [
    {"v": "3.5.23", "date": "2026-12-04 14:45", "items": [
        {"icon": "film", "tab": None,
         "uk": ("Кнопка «Експорт у Discord» в EffectCraft", "У EffectCraft з'явилась панель із кнопкою «Експорт у Discord». Вона рендерить активну композицію (робочу область), а програма сама підхоплює готовий файл: якщо він влазить у ліміт, одразу вставляє його в Discord, якщо ні, стискає й тоді вставляє. Надіслати лишається тобі (Enter). Панель відкривається сама, коли програма вперше відкриває EffectCraft, а потім її видно в меню Window. Якщо Discord закритий, файл чекає в буфері обміну: Ctrl+V у Discord, і завеликий стиснеться, як завжди."),
         "ru": ("Кнопка «Экспорт в Discord» в EffectCraft", "В EffectCraft появилась панель с кнопкой «Экспорт в Discord». Она рендерит активную композицию (рабочую область), а программа сама подхватывает готовый файл: если он влезает в лимит, сразу вставляет его в Discord, если нет, сжимает и потом вставляет. Отправить остаётся тебе (Enter). Панель открывается сама, когда программа впервые открывает EffectCraft, а потом её видно в меню Window. Если Discord закрыт, файл ждёт в буфере обмена: Ctrl+V в Discord, и слишком большой сожмётся, как обычно."),
         "en": ("Export to Discord button in EffectCraft", "EffectCraft now has a panel with an Export to Discord button. It renders the active composition (work area), and the app picks up the finished file: if it fits the limit it's pasted into Discord right away, if not it's compressed first and then pasted. Sending stays up to you (Enter). The panel opens by itself the first time the app opens EffectCraft, and after that it's in the Window menu. If Discord is closed, the file waits on the clipboard: press Ctrl+V in Discord and a too-big file gets compressed as usual.")},
    ]},
    {"v": "3.5.22", "date": "2026-12-04 14:17", "items": [
        {"icon": "download", "tab": "general",
         "uk": ("EffectCraft встановлюється сам", "Якщо EffectCraft ще не встановлений, програма один раз запропонує його поставити. Натискаєш «Встановити», вибираєш папку, і програма сама скачує з офіційної сторінки на GitHub EffectCraft і лаунчер ArtCraft (через нього EffectCraft оновлюється), перевіряє файли, встановлює і вибирає EffectCraft як редактор. Windows один раз попросить дозволу. «Не зараз» нагадає через 3 дні, а встановити можна будь-коли кнопкою в меню (Загальне → Редактор відео)."),
         "ru": ("EffectCraft устанавливается сам", "Если EffectCraft ещё не установлен, программа один раз предложит его поставить. Нажимаешь «Установить», выбираешь папку, и программа сама скачивает с официальной страницы на GitHub EffectCraft и лаунчер ArtCraft (через него EffectCraft обновляется), проверяет файлы, устанавливает и выбирает EffectCraft как редактор. Windows один раз попросит разрешения. «Не сейчас» напомнит через 3 дня, а установить можно в любой момент кнопкой в меню (Общее → Редактор видео)."),
         "en": ("EffectCraft installs itself", "If EffectCraft isn't installed yet, the app offers to install it once. Click Install, pick a folder, and the app downloads EffectCraft and the ArtCraft launcher (EffectCraft updates through it) from their official GitHub page, checks the files, installs them and sets EffectCraft as your editor. Windows asks for permission once. Not now reminds you in 3 days, and you can install any time with the button in the menu (General → Video editor).")},
    ]},
    {"v": "3.5.21", "date": "2026-12-04 13:09", "items": [
        {"icon": "edit", "tab": "general",
         "uk": ("EffectCraft замість нашого редактора", "У меню (Загальне → Редактор відео) з'явився перемикач «Наш / EffectCraft». Якщо вибрано EffectCraft, кнопка «Відкрити редактор», «Мої монтажі» і «Обрізати» у вікні стиснення відкривають EffectCraft, а відео одразу імпортується в нього з готовою композицією. Програма знаходить EffectCraft сама. Якщо не знайшла, можна вказати effectcraft.exe вручну, а доти відкривається наш редактор."),
         "ru": ("EffectCraft вместо нашего редактора", "В меню (Общее → Редактор видео) появился переключатель «Наш / EffectCraft». Если выбран EffectCraft, кнопка «Открыть редактор», «Мои монтажи» и «Обрезать» в окне сжатия открывают EffectCraft, а видео сразу импортируется в него с готовой композицией. Программа находит EffectCraft сама. Если не нашла, можно указать effectcraft.exe вручную, а до тех пор открывается наш редактор."),
         "en": ("EffectCraft instead of the built-in editor", "The menu (General → Video editor) has a new Built-in / EffectCraft switch. With EffectCraft selected, Open editor, My edits and Trim in the compress window open EffectCraft, and the video is imported right away with a ready composition. The app finds EffectCraft by itself. If it can't, you can point to effectcraft.exe, and until then the built-in editor opens.")},
    ]},
    {"v": "3.5.20", "date": "2026-12-04 11:14", "items": [
        {"icon": "cut", "tab": None,
         "uk": ("Редактор: розрізи без зупинок, як у CapCut", "Поки грає один кліп, два запасні програвачі вже відкривають і декодують два наступні й чекають на їхньому першому кадрі. На розрізі програвачі просто міняються місцями, тож відео йде далі без паузи, навіть на коротких кліпах бітового монтажу. Повзунок рухається за власним годинником програвача й більше не чекає на нього, тому не смикається на розрізах."),
         "ru": ("Редактор: склейки без остановок, как в CapCut", "Пока играет один клип, два запасных проигрывателя уже открывают и декодируют два следующих и ждут на их первом кадре. На склейке проигрыватели просто меняются местами, поэтому видео идёт дальше без паузы, даже на коротких клипах битового монтажа. Ползунок движется по собственным часам проигрывателя и больше его не ждёт, поэтому не дёргается на склейках."),
         "en": ("Editor: cuts without stops, like CapCut", "While one clip plays, two spare players already open and decode the next two and wait on their first frame. At a cut the players just swap, so the video keeps going without a pause, even on the short clips of a beat edit. The playhead follows the player's own clock and no longer waits on it, so it doesn't jerk at cuts.")},
        {"icon": "text", "tab": None,
         "uk": ("Кадр на паузі з текстом і фейдом — швидше", "Кадр з текстом або фейдом кліпа раніше щоразу рендерився окремим запуском ffmpeg (пів секунди). Тепер його малює програвач перемотки, приблизно в 2–5 разів швидше. Виправлено й помилку: на паузі кадр не враховував масштаб, обрізку й колір кліпа, доки не дорендериться. Тепер ці ефекти видно одразу. Кадр з накладками (картинка або відео поверх) і кадр з виділеним текстом поки що рендеряться по-старому."),
         "ru": ("Кадр на паузе с текстом и фейдом — быстрее", "Кадр с текстом или фейдом клипа раньше каждый раз рендерился отдельным запуском ffmpeg (полсекунды). Теперь его рисует проигрыватель перемотки, примерно в 2–5 раз быстрее. Исправлена и ошибка: на паузе кадр не учитывал масштаб, обрезку и цвет клипа, пока не дорендерится. Теперь эти эффекты видны сразу. Кадр с наложениями (картинка или видео поверх) и кадр с выделенным текстом пока рендерятся по-старому."),
         "en": ("Paused frame with text and fades is faster", "A frame with text or a clip fade used to be rendered by a separate ffmpeg run every time (half a second). The scrub player now draws it, about 2–5 times faster. A bug is fixed too: the paused frame ignored the clip's zoom, crop and colour until the render finished. Those effects now show right away. Frames with overlays (an image or video on top) and frames with a selected text still render the old way.")},
    ]},
    {"v": "3.5.19", "date": "2026-12-04 10:18", "items": [
        {"icon": "moon", "tab": None,
         "uk": ("Без емодзі в усій програмі", "Меню, редактор, «Що нового», бібліотека монтажів і плашка «Стиснути» тепер з простими лінійними іконками в стилі Moon замість емодзі. З текстів кнопок і підказок емодзі теж прибрано."),
         "ru": ("Без эмодзи во всей программе", "Меню, редактор, «Что нового», библиотека монтажей и плашка «Сжать» теперь с простыми линейными иконками в стиле Moon вместо эмодзи. Из текстов кнопок и подсказок эмодзи тоже убраны."),
         "en": ("No emoji anywhere", "The menu, editor, What's new, the edits library and the Compress pill now use simple Moon-style line icons instead of emoji. Emoji are gone from button and hint texts too.")},
        {"icon": "refresh", "tab": "whatsnew",
         "uk": ("Вкладка «Невдалі оновлення»", "Оновлення, які не спрацювали як слід і пізніше були замінені кращим рішенням, більше не змішуються зі звичайними змінами. Вони зібрані в окремій вкладці всередині «Що нового»."),
         "ru": ("Вкладка «Неудачные обновления»", "Обновления, которые сработали не так, как надо, и позже были заменены лучшим решением, больше не смешиваются с обычными изменениями. Они собраны в отдельной вкладке внутри «Что нового»."),
         "en": ("Failed updates tab", "Updates that didn't work out and were later replaced by a better fix no longer mix with the regular changes. They now live in their own tab inside What's new.")},
    ]},
    {"v": "3.5.18", "date": "2026-12-04 09:59", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Вікно стиснення: рівна поява і без емодзі", "Кружок зі значком першу пів секунди з'являвся зсунутим — тепер виїжджає рівно на своє місце. Емодзі у вікні стиснення замінено простими лінійними іконками в стилі Moon (кнопки, кружок, олівець біля розміру), з написів їх прибрано."),
         "ru": ("Окно сжатия: ровное появление и без эмодзи", "Кружок со значком первые полсекунды появлялся сдвинутым — теперь выезжает ровно на своё место. Эмодзи в окне сжатия заменены простыми линейными иконками в стиле Moon (кнопки, кружок, карандаш у размера), из надписей они убраны."),
         "en": ("Compress window: clean appearance, no emoji", "The circle with the icon used to appear shifted for the first half second; it now slides straight into place. Emoji in the compress window are replaced with simple Moon-style line icons (buttons, circle, the pencil next to the size) and removed from the texts.")},
    ]},
    {"v": "3.5.17", "date": "2026-12-04 09:51", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Нове вікно стиснення одразу працює і в нової установки", "Після встановлення програма докачує частину файлів у фоні, серед них і новий рушій вікна стиснення. Якщо файли приходили вже після першої спроби підготувати вікно, у друга до ~10 хвилин відкривалось запасне вікно. Тепер вікно готується одразу, щойно файли докачались."),
         "ru": ("Новое окно сжатия сразу работает и у новой установки", "После установки программа докачивает часть файлов в фоне, среди них и новый движок окна сжатия. Если файлы приходили уже после первой попытки подготовить окно, у друга до ~10 минут открывалось запасное окно. Теперь окно готовится сразу, как только файлы докачались."),
         "en": ("The new compress window works right away on a fresh install", "After installing, the app downloads some files in the background, including the new compress window engine. If they arrived after the first attempt to prepare the window, a friend could get the fallback window for up to ~10 minutes. The window is now prepared as soon as the files are downloaded.")},
    ]},
    {"v": "3.5.16", "date": "2026-12-04 09:41", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Вікно стиснення тепер власне вікно програми, без рамки Edge", "Раніше вікно стиснення в темі Moon було окремим вікном браузера Edge, і в нього доводилось ховати рамку й смужку з ✕. Тепер сторінка показується у власному вікні програми, як у інших програм з дизайном на CSS. Рамки й хрестика немає зовсім, закрити Edge випадково більше нічим, а вікно відкривається одразу, і вдруге теж."),
         "ru": ("Окно сжатия теперь собственное окно программы, без рамки Edge", "Раньше окно сжатия в теме Moon было отдельным окном браузера Edge, и в нём приходилось прятать рамку и полоску с ✕. Теперь страница показывается в собственном окне программы, как у других программ с дизайном на CSS. Рамки и крестика нет совсем, случайно закрыть Edge больше нечем, а окно открывается сразу, и во второй раз тоже."),
         "en": ("The compress window is now the app's own window, no Edge frame", "The Moon compress window used to be a separate Edge browser window, and its frame and ✕ bar had to be hidden. The page now shows in the app's own window, the way other apps with a CSS design do it. There is no frame or ✕ at all, nothing can close Edge by accident, and the window opens right away, the second time too.")},
    ]},
    {"v": "3.5.15", "date": "2026-12-03 21:46", "replaced": "3.5.16", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Рамки й смужки з хрестиком над вікном стиснення більше немає", "Edge малював вікно так, що Windows не могла обрізати його до картки, тому навколо було видно рамку Edge і смугу заголовка з ✕. Тепер вікно Edge запускається в режимі, де обрізка працює, і видно лише саму картку. Після оновлення програма один раз сама перезапустить це вікно."),
         "ru": ("Рамки и полоски с крестиком над окном сжатия больше нет", "Edge рисовал окно так, что Windows не могла обрезать его до карточки, поэтому вокруг была видна рамка Edge и полоса заголовка с ✕. Теперь окно Edge запускается в режиме, где обрезка работает, и видна только сама карточка. После обновления программа один раз сама перезапустит это окно."),
         "en": ("No more frame or ✕ bar above the compress window", "Edge drew the window in a way Windows couldn't clip to the card, so Edge's frame and title bar with ✕ showed around it. The Edge window now starts in a mode where clipping works, so only the card is visible. After the update the app relaunches that window once by itself.")},
    ]},
    {"v": "3.5.14", "date": "2026-12-03 21:36", "replaced": "3.5.16", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Без рамки навколо вікна стиснення", "Edge інколи сам прибирав обрізку вікна, і навколо картки з'являлась темна рамка з хрестиком. Тепер програма одразу її повертає. А якщо вікно стиснення все ж закрити хрестиком Edge, наступне відкривається за частку секунди і знову в дизайні Moon, а не запасним вікном."),
         "ru": ("Без рамки вокруг окна сжатия", "Edge иногда сам убирал обрезку окна, и вокруг карточки появлялась тёмная рамка с крестиком. Теперь программа сразу её возвращает. А если окно сжатия всё же закрыть крестиком Edge, следующее открывается за долю секунды и снова в дизайне Moon, а не запасным окном."),
         "en": ("No frame around the compress window", "Edge sometimes dropped the window clipping on its own, and a dark frame with a ✕ showed around the card. The app now restores it right away. And if the compress window is closed with Edge's ✕ anyway, the next one opens in a fraction of a second, still in the Moon design instead of the fallback window.")},
    ]},
    {"v": "3.5.13", "date": "2026-12-03 21:30", "replaced": "3.5.16", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Вікно стиснення в темі Moon більше не «ламається» після закриття", "Над карткою було видно смугу заголовка Edge з власною кнопкою ✕. Натискання на неї закривало Edge, і наступний Ctrl+V показував запасне вікно замість звичайного. Тепер ця смуга схована, і вікно щоразу відкривається в дизайні Moon."),
         "ru": ("Окно сжатия в теме Moon больше не «ломается» после закрытия", "Над карточкой была видна полоса заголовка Edge со своей кнопкой ✕. Нажатие на неё закрывало Edge, и следующий Ctrl+V показывал запасное окно вместо обычного. Теперь эта полоса скрыта, и окно каждый раз открывается в дизайне Moon."),
         "en": ("The Moon compress window no longer breaks after closing", "An Edge title bar with its own ✕ showed above the card. Clicking it closed Edge, so the next Ctrl+V showed the fallback window instead of the normal one. That bar is now hidden, and the window opens in the Moon design every time.")},
    ]},
    {"v": "3.5.12", "date": "2026-12-03 21:23", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Нове вікно стиснення готується одразу", "Після закриття вікна стиснення нове тепер готується одразу, без паузи."),
         "ru": ("Новое окно сжатия готовится сразу", "После закрытия окна сжатия новое теперь готовится сразу, без паузы."),
         "en": ("A new compress window is prepared right away", "After the compress window closes, a new one is now prepared at once, with no pause.")},
    ]},
    {"v": "3.5.11", "date": "2026-12-03 21:19", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Після закриття вікно стиснення знову з'являється одразу", "Якщо закрити вікно стиснення через Alt+F4 або хрестик Windows, програма вважала його відкритим: наступний Ctrl+V нічого не робив або дуже довго чекав. Тепер таке закриття розпізнається, а повторний Ctrl+V того самого файлу не починає очікування заново."),
         "ru": ("После закрытия окно сжатия снова появляется сразу", "Если закрыть окно сжатия через Alt+F4 или крестик Windows, программа считала его открытым: следующий Ctrl+V ничего не делал или очень долго ждал. Теперь такое закрытие распознаётся, а повторный Ctrl+V того же файла не начинает ожидание заново."),
         "en": ("The compress window comes back right after closing", "Closing the compress window with Alt+F4 or the Windows close button left the app thinking it was still open: the next Ctrl+V did nothing or took very long. That close is now detected, and pressing Ctrl+V again on the same file no longer restarts the wait.")},
    ]},
    {"v": "3.5.10", "date": "2026-12-03 21:13", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Вікно стиснення не буває порожнім", "Якщо сторінка вікна стиснення в темі Moon «заснула», після Ctrl+V показувалось порожнє вікно, якого не видно. Тепер, якщо вона не відповіла за 2,5 с, одразу з'являється звичайне вікно стиснення, а зависле перезапускається."),
         "ru": ("Окно сжатия не бывает пустым", "Если страница окна сжатия в теме Moon «засыпала», после Ctrl+V показывалось пустое невидимое окно. Теперь, если она не ответила за 2,5 с, сразу появляется обычное окно сжатия, а зависшее перезапускается."),
         "en": ("The compress window is never blank", "If the Moon compress window page fell asleep, Ctrl+V showed an empty, invisible window. Now, if it doesn't answer within 2.5 s, the regular compress window appears right away and the stuck one is relaunched.")},
    ]},
    {"v": "3.5.9", "date": "2026-12-03 21:10", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Вікно стиснення з'являється завжди", "Інколи після Ctrl+V великого файлу вікно не з'являлось: буфер обміну саме був зайнятий, диск «спав», або Windows вимикала перехоплення клавіш. Тепер файли з буфера перевіряються заздалегідь у фоні, перехоплення щохвилини відновлюється, а Ctrl+V при вже відкритому вікні показує його або відкриває нове."),
         "ru": ("Окно сжатия появляется всегда", "Иногда после Ctrl+V большого файла окно не появлялось: буфер обмена был занят, диск «спал», или Windows отключала перехват клавиш. Теперь файлы из буфера проверяются заранее в фоне, перехват каждую минуту восстанавливается, а Ctrl+V при уже открытом окне показывает его или открывает новое."),
         "en": ("The compress window always shows up", "Sometimes Ctrl+V on a big file showed no window: the clipboard was busy, the disk was asleep, or Windows dropped the key hook. Clipboard files are now checked ahead of time in the background, the hook is restored every minute, and Ctrl+V with a window already open shows it or opens a new one.")},
    ]},
    {"v": "3.5.8", "date": "2026-12-03 20:33", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Оновлення з меню більше не падає", "Якщо якийсь файл програми був зайнятий (шрифт або антивірус), кнопка «Оновити» видавала помилку і нічого не оновлювала. Тепер зайнятий файл замінюється в обхід, а решта оновлюється в будь-якому разі."),
         "ru": ("Обновление из меню больше не падает", "Если какой-то файл программы был занят (шрифт или антивирус), кнопка «Обновить» выдавала ошибку и ничего не обновляла. Теперь занятый файл заменяется в обход, а остальное обновляется в любом случае."),
         "en": ("Updating from the menu no longer fails", "If a program file was in use (a font or an antivirus scan), the Update button failed and updated nothing. A busy file is now replaced another way, and everything else is updated regardless.")},
        {"icon": "wrench", "tab": None,
         "uk": ("Вікно стиснення не зависає при запуску", "Іноді відповідь програми сторінці вікна стиснення ламалась, і воно відкривалось порожнім. Виправлено."),
         "ru": ("Окно сжатия не зависает при запуске", "Иногда ответ программы странице окна сжатия ломался, и оно открывалось пустым. Исправлено."),
         "en": ("The compress window no longer hangs on start", "Sometimes the app's reply to the compress window page broke and it opened blank. Fixed.")},
        {"icon": "wrench", "tab": None,
         "uk": ("Більше ніяких десятків вікон «127.0.0.1»", "Якщо вікно стиснення не могло завантажитись, програма кожні 10 секунд відкривала нове, і їх накопичувались десятки. Тепер завислі вікна закриваються, а після трьох невдалих спроб програма просто відкриває звичайне вікно стиснення."),
         "ru": ("Больше никаких десятков окон «127.0.0.1»", "Если окно сжатия не могло загрузиться, программа каждые 10 секунд открывала новое, и их набирались десятки. Теперь зависшие окна закрываются, а после трёх неудачных попыток программа просто открывает обычное окно сжатия."),
         "en": ("No more dozens of “127.0.0.1” windows", "If the compress window could not load, the app opened a new one every 10 seconds and dozens piled up. Stuck windows are now closed, and after three failed tries the app simply uses the regular compress window.")},
    ]},
    {"v": "3.5.7", "date": "2026-11-27 12:02", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Без вічного перезапуску після оновлення", "Одразу після виходу нової версії програма могла перезапускатись по колу і не відкриватись. Тепер після оновлення вона перезапускається не більше одного разу."),
         "ru": ("Без вечного перезапуска после обновления", "Сразу после выхода новой версии программа могла перезапускаться по кругу и не открываться. Теперь после обновления она перезапускается не больше одного раза."),
         "en": ("No endless restart after an update", "Right after a new version came out, the app could restart in a loop and never open. Now it restarts at most once after an update.")},
    ]},
    {"v": "3.5.6", "date": "2026-11-27 11:57", "items": [
        {"icon": "moon", "tab": None,
         "uk": ("Місяць у вікні стиснення живий", "Місяць і промені у вікні стиснення знову рухаються весь час. Пауза, коли вікно неактивне, тепер лише для головного меню."),
         "ru": ("Луна в окне сжатия живая", "Луна и лучи в окне сжатия снова двигаются всё время. Пауза, когда окно неактивно, теперь только для главного меню."),
         "en": ("Live moon in the compress window", "The moon and rays in the compress window animate all the time again. Pausing when inactive now applies only to the main menu.")},
    ]},
    {"v": "3.5.5", "date": "2026-11-27 11:52", "items": [
        {"icon": "shrink", "tab": None,
         "uk": ("Вікно стиснення відкривається завжди", "Раніше після важкого стиснення чи сну ПК вікно стиснення могло зникнути — тоді Ctrl+V не відкривав нічого або показував старе «криве» вікно. Тепер програма сама тримає його готовим, а якщо треба — запускає й чекає кілька секунд. Порожня картка без кнопок теж більше не з'являється."),
         "ru": ("Окно сжатия открывается всегда", "Раньше после тяжёлого сжатия или сна ПК окно сжатия могло пропасть — тогда Ctrl+V не открывал ничего или показывал старое «кривое» окно. Теперь программа сама держит его готовым, а если нужно — запускает и ждёт несколько секунд. Пустая карточка без кнопок тоже больше не появляется."),
         "en": ("The compress window always opens", "Before, after a heavy compression or PC sleep the compress window could disappear — then Ctrl+V opened nothing or the old crooked window. Now the app keeps it ready and, if needed, starts it and waits a few seconds. The empty card without buttons no longer appears either.")},
    ]},
    {"v": "3.5.4", "date": "2026-11-20 11:23", "items": [
        {"icon": "sparkle", "tab": None,
         "uk": ("Тягнути й масштабувати — одразу", "Відео, накладка чи текст на прев'ю тепер рухаються й змінюють розмір миттєво, як у CapCut (раніше — з великою затримкою або ніяк). Натиснув і тягнеш одразу; подвійний клік без руху — скинути."),
         "ru": ("Тянуть и масштабировать — сразу", "Видео, наложение или текст на превью теперь двигаются и меняют размер мгновенно, как в CapCut (раньше — с большой задержкой или никак). Нажал и тянешь сразу; двойной клик без движения — сбросить."),
         "en": ("Instant drag and scale", "Video, overlays and text on the preview now move and resize instantly, like in CapCut (before: big delay or not at all). Press and drag right away; double-click without moving resets.")},
        {"icon": "palette", "tab": None,
         "uk": ("Колір за ключами", "Ключові кадри ◆ тепер плавно змінюють і колір: яскравість, контраст, насиченість, тон."),
         "ru": ("Цвет по ключам", "Ключевые кадры ◆ теперь плавно меняют и цвет: яркость, контраст, насыщенность, тон."),
         "en": ("Color keyframes", "◆ keyframes now animate color too: brightness, contrast, saturation and hue.")},
        {"icon": "moon", "tab": None,
         "uk": ("Меню не вантажить ПК", "Анімація місяця — до 60 кадрів/с і зупиняється, коли вікно меню неактивне (раніше на моніторі 180 Гц Edge брав 20–35% процесора)."),
         "ru": ("Меню не грузит ПК", "Анимация луны — до 60 кадров/с и останавливается, когда окно меню неактивно (раньше на мониторе 180 Гц Edge брал 20–35% процессора)."),
         "en": ("Menu no longer loads the PC", "The moon animation is capped at 60 fps and stops when the menu window is inactive (before, on a 180 Hz monitor Edge used 20–35% CPU).")},
    ]},
    {"v": "3.5.3", "date": "2026-11-20 10:58", "items": [
        {"icon": "text", "tab": None,
         "uk": ("Наша назва всюди", "На панелі завдань і в меню правої кнопки тепер «Discord Auto-Compress» з нашим значком, а не «Microsoft Edge». Сповіщення теж підписані назвою програми."),
         "ru": ("Наше название везде", "На панели задач и в меню правой кнопки теперь «Discord Auto-Compress» с нашим значком, а не «Microsoft Edge». Уведомления тоже подписаны названием программы."),
         "en": ("Our name everywhere", "The taskbar and its right-click menu now say Discord Auto-Compress with our icon instead of Microsoft Edge. Notifications are labeled with the app name too.")},
    ]},
    {"v": "3.5.2", "date": "2026-11-20 10:55", "items": [
        {"icon": "refresh", "tab": None,
         "uk": ("Оновлення без зайвого перезапуску", "Якщо програма оновилась сама під час запуску, вона одразу перезапускається в нову версію (коли нічого не стискає і редактор закритий) — раніше нова версія з'являлась лише після ще одного запуску."),
         "ru": ("Обновление без лишнего перезапуска", "Если программа обновилась сама во время запуска, она сразу перезапускается в новую версию (когда ничего не сжимает и редактор закрыт) — раньше новая версия появлялась только после ещё одного запуска."),
         "en": ("Updates apply right away", "If the app updates itself while starting, it now restarts into the new version (when nothing is compressing and the editor is closed) — before, the new version only showed up after another restart.")},
    ]},
    {"v": "3.5.1", "date": "2026-11-20 10:44", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("«Що нового» знову відкривається", "Після оновлення замість «Що нового» могло відкритись меню у вузькому вікні — тепер сторінка завжди та, що треба. Вікно стиснення знову правильно рахує свою рамку."),
         "ru": ("«Что нового» снова открывается", "После обновления вместо «Что нового» могло открыться меню в узком окне — теперь страница всегда нужная. Окно сжатия снова правильно считает свою рамку."),
         "en": ("What's new opens again", "After an update the menu could open in the narrow What's new window instead — now the right page always shows. The compress window measures its frame correctly again.")},
    ]},
    {"v": "3.5.0", "date": "2026-11-20 10:40", "items": [
        {"icon": "text", "tab": None,
         "uk": ("Текст як у CapCut", "Шаблони (Мем, Субтитри, Машинка, Неон, Геймінг…), 11 шрифтів, колір обведення й фону, анімації появи / зникнення / циклу: друкарська машинка, падіння, зсуви, пульс, хвиля."),
         "ru": ("Текст как в CapCut", "Шаблоны (Мем, Субтитры, Машинка, Неон, Гейминг…), 11 шрифтов, цвет обводки и фона, анимации появления / исчезновения / цикла: печатная машинка, падение, сдвиги, пульс, волна."),
         "en": ("CapCut-style text", "Templates (Meme, Subtitle, Typewriter, Neon, Gaming…), 11 fonts, stroke and background colors, In / Out / Loop animations: typewriter, drop, slides, heartbeat, wave.")},
        {"icon": "smile", "tab": None,
         "uk": ("Наліпки", "Вкладка «Наліпки»: 50 емодзі у високій якості. Наліпка — це накладка: тягай, масштабуй, став ключі й маски."),
         "ru": ("Наклейки", "Вкладка «Наклейки»: 50 эмодзи в высоком качестве. Наклейка — это наложение: двигай, масштабируй, ставь ключи и маски."),
         "en": ("Stickers", "Stickers tab: 50 high-quality emoji. A sticker is an overlay: move, scale, add keyframes and masks.")},
        {"icon": "frame", "tab": None,
         "uk": ("Кілька кліпів, копіювати / вставити", "Затисни мишку на порожньому місці доріжки й обведи кліпи рамкою (або Ctrl / Shift + клік, Ctrl+A). Ctrl+C / Ctrl+X / Ctrl+V — кліпи, накладки, тексти, звуки."),
         "ru": ("Несколько клипов, копировать / вставить", "Зажми мышку на пустом месте дорожки и обведи клипы рамкой (или Ctrl / Shift + клик, Ctrl+A). Ctrl+C / Ctrl+X / Ctrl+V — клипы, наложения, тексты, звуки."),
         "en": ("Multi-select, copy / paste", "Drag a box from an empty spot on the timeline (or Ctrl / Shift + click, Ctrl+A). Ctrl+C / Ctrl+X / Ctrl+V for clips, overlays, texts and sounds.")},
        {"icon": "layers", "tab": None,
         "uk": ("Шари і ключі накладок", "Обирай, яке відео чи фото поверх: Наверх / Вище / Нижче / Вниз (або Ctrl+] / Ctrl+[). Накладки теж мають ключові кадри: масштаб, позиція, прозорість."),
         "ru": ("Слои и ключи наложений", "Выбирай, какое видео или фото сверху: Наверх / Выше / Ниже / Вниз (или Ctrl+] / Ctrl+[). Наложения тоже имеют ключевые кадры: масштаб, позиция, прозрачность."),
         "en": ("Layers and overlay keyframes", "Choose which video or photo is on top: To top / Up / Down / To bottom (or Ctrl+] / Ctrl+[). Overlays get keyframes too: scale, position, opacity.")},
        {"icon": "audio", "tab": None,
         "uk": ("Біти музики", "У звуку: «Автобіти» знаходить удари, «Позначка» ставить вручну — кліпи й повзунок липнуть до бітів."),
         "ru": ("Биты музыки", "У звука: «Автобиты» находит удары, «Отметка» ставит вручную — клипы и ползунок липнут к битам."),
         "en": ("Music beats", "On a sound: Auto beats finds the hits, Mark adds one by hand — clips and the playhead snap to beats.")},
    ]},
    {"v": "3.4.0", "date": "2026-11-20 10:40", "items": [
        {"icon": "sparkle", "tab": None,
         "uk": ("Ключові кадри", "Кнопка ◆ (або K): постав ключ, пересунь плейхед, зміни масштаб / позицію / поворот / непрозорість / гучність — рух між ключами плавний. [ і ] — до сусіднього ключа."),
         "ru": ("Ключевые кадры", "Кнопка ◆ (или K): поставь ключ, передвинь плейхед, измени масштаб / позицию / поворот / непрозрачность / громкость — движение между ключами плавное. [ и ] — к соседнему ключу."),
         "en": ("Keyframes", "Press ◆ (or K), move the playhead and change scale / position / rotation / opacity / volume — it animates smoothly between keyframes. [ and ] jump between them.")},
        {"icon": "sparkle", "tab": None,
         "uk": ("Криві швидкості", "Монтаж, Герой, Куля, Стрибок, Спалах in / out — у вкладці «Швидкість»; звук теж прискорюється й сповільнюється."),
         "ru": ("Кривые скорости", "Монтаж, Герой, Пуля, Прыжок, Вспышка in / out — во вкладке «Скорость»; звук тоже ускоряется и замедляется."),
         "en": ("Speed curves", "Montage, Hero, Bullet, Jump cut, Flash in / out in the Speed tab; audio follows the curve too.")},
        {"icon": "snow", "tab": None,
         "uk": ("Стоп-кадр, реверс, видалити зліва / справа", "Нові кнопки над доріжкою: стоп-кадр на 3 с, реверс кліпа, Q / W — відрізати все ліворуч або праворуч від плейхеда, дзеркало, поворот."),
         "ru": ("Стоп-кадр, реверс, удалить слева / справа", "Новые кнопки над дорожкой: стоп-кадр на 3 с, реверс клипа, Q / W — отрезать всё слева или справа от плейхеда, зеркало, поворот."),
         "en": ("Freeze, reverse, delete left / right", "New toolbar buttons: 3 s freeze frame, reverse a clip, Q / W to cut everything left or right of the playhead, mirror, rotate.")},
        {"icon": "sparkle", "tab": None,
         "uk": ("Ефекти, кадрування, коригування", "Вкладка «Ефекти» (глітч, VHS, стара плівка, трясіння, веселка, пікселі…), кадрування, непрозорість кліпа, температура, відтінок, світлі / тіні, різкість, віньєтка, зерно, стабілізація, розмиття руху."),
         "ru": ("Эффекты, кадрирование, коррекция", "Вкладка «Эффекты» (глитч, VHS, старая плёнка, тряска, радуга, пиксели…), кадрирование, непрозрачность клипа, температура, оттенок, светлые / тени, резкость, виньетка, зерно, стабилизация, размытие движения."),
         "en": ("Effects, crop, adjustments", "Effects tab (glitch, VHS, old film, shake, rainbow, pixelate…), crop, clip opacity, temperature, tint, highlights / shadows, sharpen, vignette, grain, stabilize, motion blur.")},
        {"icon": "layers", "tab": None,
         "uk": ("Хромакей і маски", "Для накладок: прибрати зелений / синій / чорний / білий фон і маски (коло, серце, зірка, прямокутник, половина, смуга)."),
         "ru": ("Хромакей и маски", "Для наложений: убрать зелёный / синий / чёрный / белый фон и маски (круг, сердце, звезда, прямоугольник, половина, полоса)."),
         "en": ("Chroma key and masks", "For overlays: remove a green / blue / black / white background, plus masks (circle, heart, star, rectangle, split, linear).")},
        {"icon": "audio", "tab": None,
         "uk": ("Озвучка, шумодав, кольоровий фон", "Озвучити текст голосом Windows, зменшити шум і покращити голос, фон кадру будь-якого кольору."),
         "ru": ("Озвучка, шумодав, цветной фон", "Озвучить текст голосом Windows, уменьшить шум и улучшить голос, фон кадра любого цвета."),
         "en": ("Text to speech, denoise, color background", "Read text aloud with a Windows voice, reduce noise and enhance voice, any color as the frame background.")},
    ]},
    {"v": "3.3.0", "date": "2026-11-20 04:00", "items": [
        {"icon": "video", "tab": None,
         "uk": ("Новий вигляд редактора", "Редактор у стилі відеоредакторів: темно-сірі панелі з бірюзовим акцентом. Зліва — панель Медіа · Аудіо · Текст · Переходи · Фільтри, справа — вкладки Відео · Аудіо · Швидкість · Анімація · Колір."),
         "ru": ("Новый вид редактора", "Редактор в стиле видеоредакторов: тёмно-серые панели с бирюзовым акцентом. Слева — панель Медиа · Аудио · Текст · Переходы · Фильтры, справа — вкладки Видео · Аудио · Скорость · Анимация · Цвет."),
         "en": ("New editor look", "The editor now looks like a real video editor: dark grey panels with a teal accent. Left: Media · Audio · Text · Transitions · Filters. Right: Video · Audio · Speed · Animation · Adjust tabs.")},
        {"icon": "sparkle", "tab": None,
         "uk": ("Анімації кліпів", "Поява, зникнення і комбо: наближення, зсуви, оберт, гойдання, трясіння, спалах, пульс та інші. Наведи на плитку — побачиш рух; вони однакові в перегляді й у готовому файлі."),
         "ru": ("Анимации клипов", "Появление, исчезновение и комбо: приближение, сдвиги, вращение, качание, тряска, вспышка, пульс и другие. Наведи на плитку — увидишь движение; они одинаковые в просмотре и в готовом файле."),
         "en": ("Clip animations", "In, Out and Combo: zoom, slides, spin, swing, shake, flash, pulse and more. Hover a tile to see the motion; they look the same in preview and in the saved file.")},
        {"icon": "frame", "tab": None,
         "uk": ("Трансформація числами", "Масштаб, позиція X / Y і довільний поворот у градусах — у вкладці «Відео»."),
         "ru": ("Трансформация числами", "Масштаб, позиция X / Y и произвольный поворот в градусах — во вкладке «Видео»."),
         "en": ("Transform with numbers", "Scale, X / Y position and free rotation in degrees in the Video tab.")},
    ]},
    {"v": "3.2.9", "date": "2026-11-20 03:00", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("«Що нового» не розтягується", "Після оновлення вікно «Що нового» більше не стає широким через секунду — його не перебиває меню, що відкривалось одночасно."),
         "ru": ("«Что нового» не растягивается", "После обновления окно «Что нового» больше не становится широким через секунду — его не перебивает меню, открывавшееся одновременно."),
         "en": ("What's new stays narrow", "After an update the What's new window no longer turns wide a second later — the menu that opened at the same time no longer overrides it.")},
    ]},
    {"v": "3.2.8", "date": "2026-11-20 02:30", "items": [
        {"icon": "moon", "tab": None,
         "uk": ("Moon більше не вантажить ПК", "Сховані вікна (меню і вікно стиснення) більше не малюють місяць у фоні — раніше це постійно їло процесор і відеокарту. Після іншої теми зайві вікна закриваються."),
         "ru": ("Moon больше не грузит ПК", "Скрытые окна (меню и окно сжатия) больше не рисуют луну в фоне — раньше это постоянно ело процессор и видеокарту. При другой теме лишние окна закрываются."),
         "en": ("Moon no longer loads your PC", "Hidden windows (menu and compress window) no longer draw the moon in the background — before, this constantly used CPU and GPU. With another theme the extra windows are closed.")},
        {"icon": "wrench", "tab": None,
         "uk": ("Виправлення", "Після кількох стискань вікно стиснення могло бути порожнім, а меню відкривалось не на тій сторінці. Помилка тосту «Збережено» в меню. Розміри оновлення англійською."),
         "ru": ("Исправления", "После нескольких сжатий окно сжатия могло быть пустым, а меню открывалось не на той странице. Ошибка тоста «Сохранено» в меню. Размеры обновления на английском."),
         "en": ("Fixes", "After a few compressions the compress window could be empty and the menu opened on the wrong page. Fixed the \"Saved\" toast error in the menu. Update sizes now in English units.")},
    ]},
    {"v": "3.2.7", "date": "2026-11-20 01:40", "items": [
        {"icon": "bolt", "tab": None,
         "uk": ("Вікна з'являються вже готовими", "Вікно показується лише тоді, коли воно вже намальоване і з нашою назвою. Сховані вікна не «засинають», тож відкриваються швидше. Вікно стиснення без чужої рамки — усі кнопки влазять. «Що нового» знову вузьке, як раніше."),
         "ru": ("Окна появляются уже готовыми", "Окно показывается только тогда, когда оно уже нарисовано и с нашим названием. Скрытые окна не «засыпают», поэтому открываются быстрее. Окно сжатия без чужой рамки — все кнопки помещаются. «Что нового» снова узкое, как раньше."),
         "en": ("Windows appear ready", "A window is shown only once it is drawn and has our title. Hidden windows don't go to sleep, so they open faster. The compress window has no foreign frame — all buttons fit. What's new is narrow again.")},
    ]},
    {"v": "3.2.6", "date": "2026-11-20 01:00", "items": [
        {"icon": "bolt", "tab": None,
         "uk": ("Меню відкривається миттєво", "Вікно меню готується заздалегідь схованим, тож відкривається одразу — і з першої миті з нашим значком і назвою."),
         "ru": ("Меню открывается мгновенно", "Окно меню готовится заранее скрытым, поэтому открывается сразу — и с первого мгновения с нашим значком и названием."),
         "en": ("Menu opens instantly", "The menu window is prepared hidden in advance, so it opens right away with our icon and title from the first moment.")},
    ]},
    {"v": "3.2.5", "date": "2026-11-20 00:30", "items": [
        {"icon": "image", "tab": None,
         "uk": ("Значок і назва одразу", "Веб-вікна з першої миті мають нашу назву й значок — без «планетки» й адреси під час завантаження."),
         "ru": ("Значок и название сразу", "Веб-окна с первого мгновения имеют наше название и значок — без «планетки» и адреса во время загрузки."),
         "en": ("Icon and title right away", "Web windows show our title and icon from the first moment — no globe and address while loading.")},
    ]},
    {"v": "3.2.4", "date": "2026-11-20 00:10", "items": [
        {"icon": "image", "tab": None,
         "uk": ("Наша іконка", "На панелі задач у веб-вікон тепер іконка програми, а не «планета». Вікно стиснення на панелі задач не з'являється."),
         "ru": ("Наша иконка", "На панели задач у веб-окон теперь иконка программы, а не «планета». Окно сжатия на панели задач не появляется."),
         "en": ("Our icon", "Web windows now show the app icon in the taskbar instead of a globe. The compress window no longer appears in the taskbar.")},
    ]},
    {"v": "3.2.3", "date": "2026-11-19 23:55", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Вікна закриваються самі", "Після оновлення чи виходу з програми веб-вікна (меню, «Мої монтажі», «Що нового») закриваються, а не лишаються висіти."),
         "ru": ("Окна закрываются сами", "После обновления или выхода из программы веб-окна (меню, «Мои монтажи», «Что нового») закрываются, а не остаются висеть."),
         "en": ("Windows close themselves", "After an update or quitting the app, web windows (menu, My edits, What's new) close instead of hanging around.")},
    ]},
    {"v": "3.2.2", "date": "2026-11-19 23:40", "items": [
        {"icon": "palette", "tab": "appearance",
         "uk": ("Інші теми знову працюють", "Вибери Discord, Midnight, Doki Doki чи Aero — меню відкриється в цій темі. Вибери Moon — повернеться веб-дизайн."),
         "ru": ("Другие темы снова работают", "Выбери Discord, Midnight, Doki Doki или Aero — меню откроется в этой теме. Выбери Moon — вернётся веб-дизайн."),
         "en": ("Other themes work again", "Pick Discord, Midnight, Doki Doki or Aero and the menu opens in that theme. Pick Moon to get the web design back.")},
    ]},
    {"v": "3.2.1", "date": "2026-11-19 23:10", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Меню завжди у веб-дизайні", "Веб-вікна мають свої заголовки, тож програма більше не плутає їх зі старим меню."),
         "ru": ("Меню всегда в веб-дизайне", "У веб-окон свои заголовки, поэтому программа больше не путает их со старым меню."),
         "en": ("Menu always in the web design", "Web windows have their own titles, so the app no longer confuses them with the old menu.")},
    ]},
    {"v": "3.2", "date": "2026-11-19 22:30", "items": [
        {"icon": "moon", "tab": None,
         "uk": ("Веб-дизайн Moon", "Меню, «Мої монтажі», «Що нового» і вікно стиснення тепер веб-сторінки: справжнє скло з розмиттям, луна з променями рухається плавно з частотою твого монітора (60, 144, 180 Гц…), промені світять крізь кнопки."),
         "ru": ("Веб-дизайн Moon", "Меню, «Мои монтажи», «Что нового» и окно сжатия теперь веб-страницы: настоящее стекло с размытием, луна с лучами двигается плавно с частотой твоего монитора (60, 144, 180 Гц…), лучи светят сквозь кнопки."),
         "en": ("Moon web design", "Menu, My edits, What's new and the compress window are now web pages: real frosted glass, the moon and rays move smoothly at your monitor's refresh rate (60, 144, 180 Hz…), rays shine through buttons.")},
        {"icon": "bolt", "tab": None,
         "uk": ("Відкривається одразу", "Вікно стиснення готується заздалегідь у фоні, тож після Ctrl+V з'являється без очікування. Немає Edge — працює старе вікно."),
         "ru": ("Открывается сразу", "Окно сжатия готовится заранее в фоне, поэтому после Ctrl+V появляется без ожидания. Нет Edge — работает старое окно."),
         "en": ("Opens instantly", "The compress window is prepared in the background, so it appears right after Ctrl+V. No Edge — the old window is used.")},
    ]},
    {"v": "3.1", "date": "2026-11-19 19:40", "items": [
        {"icon": "moon", "tab": "appearance",
         "uk": ("Новий дизайн Moon", "Чорне тло, білий і сірий без кольорів, місяць з променями справа вгорі — він ледь плаває, промені гойдаються. Скляні кнопки, нові перемикачі й повзунки."),
         "ru": ("Новый дизайн Moon", "Чёрный фон, белый и серый без цветов, луна с лучами справа вверху — она слегка плавает, лучи покачиваются. Стеклянные кнопки, новые переключатели и ползунки."),
         "en": ("New Moon design", "Black background, only white and grey, a moon with light rays in the top-right that gently drifts and sways. Glass buttons, new toggles and sliders.")},
        {"icon": "text", "tab": "appearance",
         "uk": ("Нові шрифти", "Заголовки — Instrument Serif курсивом, текст — Manrope, підписи й цифри — JetBrains Mono. Шрифти вбудовані, нічого ставити не треба. Старі теми — у «Вигляді»."),
         "ru": ("Новые шрифты", "Заголовки — Instrument Serif курсивом, текст — Manrope, подписи и цифры — JetBrains Mono. Шрифты встроены, ничего ставить не нужно. Старые темы — в «Виде»."),
         "en": ("New fonts", "Titles in Instrument Serif italic, text in Manrope, labels and numbers in JetBrains Mono. Fonts are built in, nothing to install. Old themes are under Appearance.")},
    ]},
    {"v": "3.0.4", "date": "2026-11-19 18:20", "items": [
        {"icon": "refresh", "tab": "updates",
         "uk": ("Видно, що качається", "«Оновити» одразу пише, скільки оновлених файлів і скільки МБ буде скачано (і програвач, якщо його ще нема), і качає тільки змінені файли."),
         "ru": ("Видно, что качается", "«Обновить» сразу пишет, сколько обновлённых файлов и сколько МБ будет скачано (и плеер, если его ещё нет), и качает только изменённые файлы."),
         "en": ("See what downloads", "“Update” shows how many updated files and how many MB will download (plus the player if missing), and fetches only changed files.")},
        {"icon": "wrench", "tab": "updates",
         "uk": ("Більше не «вже остання» на старій версії", "Якщо нові файли вже скачались у фоні, а програма ще працює зі старими, «Оновити» тепер сам її перезапускає."),
         "ru": ("Больше не «уже последняя» на старой версии", "Если новые файлы уже скачались в фоне, а программа ещё работает со старыми, «Обновить» теперь сам её перезапускает."),
         "en": ("No more “up to date” on an old version", "If new files were already fetched in the background while the app still runs the old ones, “Update” now restarts it.")},
    ]},
    {"v": "3.0.3", "date": "2026-11-19 17:30", "items": [
        {"icon": "sliders", "tab": None,
         "uk": ("Гучність наживо", "Тягни повзунок гучності, поки відео грає, — звук міняється одразу, плавно і без клацання. Відео не зупиняється і не перезапускається."),
         "ru": ("Громкость вживую", "Тяни ползунок громкости, пока видео играет, — звук меняется сразу, плавно и без щелчков. Видео не останавливается и не перезапускается."),
         "en": ("Live volume", "Drag the volume slider while the video plays: the sound changes instantly and smoothly, with no clicks. The video doesn't stop or restart.")},
    ]},
    {"v": "3.0.2", "date": "2026-11-19 16:40", "items": [
        {"icon": "sound", "tab": None,
         "uk": ("Гучність, яку чути", "Права частина повзунка тепер плавно йде +10…+60 dB — кожен рух робить голосніше. Лише останній кусок — до +888 dB, де звук уже «рве». Підсилення — чисте множення з жорстким обрізанням, без лімітера."),
         "ru": ("Громкость, которую слышно", "Правая часть ползунка теперь плавно идёт +10…+60 dB — каждое движение делает громче. Только последний кусок — до +888 dB, где звук уже «рвёт». Усиление — чистое умножение с жёстким обрезанием, без лимитера."),
         "en": ("Volume you can hear", "The right side of the slider now goes smoothly through +10…+60 dB, so every move is louder. Only the last bit goes to +888 dB, where the sound just tears. Boost is a plain multiply with hard clipping, no limiter.")},
    ]},
    {"v": "3.0.1", "date": "2026-11-18 16:40", "items": [
        {"icon": "sparkle", "tab": None,
         "uk": ("Кадр іде за повзунком", "На паузі картинка миттєво слідує за білим повзунком — без затримки, ще до запуску."),
         "ru": ("Кадр идёт за ползунком", "На паузе картинка мгновенно следует за белым ползунком — без задержки, ещё до запуска."),
         "en": ("Frame follows the playhead", "While paused, the picture follows the white playhead instantly, even before you press play.")},
        {"icon": "sparkle", "tab": "whatsnew",
         "uk": ("Усе нове одразу", "Після оновлення «Що нового» показує зміни всіх версій, які ти пропустив, а не тільки останньої. Довгі описи більше не вилазять."),
         "ru": ("Всё новое сразу", "После обновления «Что нового» показывает изменения всех версий, которые ты пропустил, а не только последней. Длинные описания больше не вылазят."),
         "en": ("Everything new at once", "After an update, “What's new” shows changes from every version you skipped, not just the last one. Long descriptions no longer overflow.")},
    ]},
    {"v": "3.0", "date": "2026-11-18 15:30", "items": [
        {"icon": "bolt", "tab": None,
         "uk": ("Миттєвий запуск у редакторі", "Новий вбудований програвач: старт, пауза і продовження — без затримки, як у CapCut. Зміни ефектів і звуку чути одразу, не зупиняючи відео."),
         "ru": ("Мгновенный запуск в редакторе", "Новый встроенный плеер: старт, пауза и продолжение — без задержки, как в CapCut. Изменения эффектов и звука слышно сразу, не останавливая видео."),
         "en": ("Instant play in the editor", "New built-in player: play, pause and resume with no delay, like CapCut. Effect and sound changes apply live without stopping the video.")},
        {"icon": "refresh", "tab": "updates",
         "uk": ("Оновлення зі смужкою", "«Оновити» показує, скільки лишилось, сам качає новий програвач (3 джерела, без архіваторів; не вийшло — пише і пробує знову) і сам перезапускає програму."),
         "ru": ("Обновление с полоской", "«Обновить» показывает, сколько осталось, сам качает новый плеер (3 источника, без архиваторов; не вышло — пишет и пробует снова) и сам перезапускает программу."),
         "en": ("Update with a progress bar", "“Update” shows the progress, downloads the new player itself (3 sources, no archiver needed; if it fails it says so and retries) and restarts the app.")},
    ]},
    {"v": "2.9.2", "date": "2026-11-18 12:55", "items": [
        {"icon": "audio", "tab": None,
         "uk": ("Музику чути завжди", "Додана музика тепер грає і в порожньому проєкті, і під фото, і під відео без звуку. Після закриття редактора нічого не грає."),
         "ru": ("Музыку слышно всегда", "Добавленная музыка теперь играет и в пустом проекте, и под фото, и под видео без звука. После закрытия редактора ничего не играет."),
         "en": ("Music always plays", "Added music now plays in an empty project, over photos and over silent videos. Nothing keeps playing after the editor is closed.")},
    ]},
    {"v": "2.9.1", "date": "2026-11-18 12:35", "items": [
        {"icon": "cut", "tab": "general",
         "uk": ("Редактор без вибору файла", "«Відкрити редактор» одразу відкриває порожній проєкт — перетягни або додай відео, фото чи звук."),
         "ru": ("Редактор без выбора файла", "«Открыть редактор» сразу открывает пустой проект — перетащи или добавь видео, фото или звук."),
         "en": ("Editor without picking a file", "“Open editor” opens an empty project right away — drop or add a video, photo or sound.")},
    ]},
    {"v": "2.9", "date": "2026-11-18 12:22", "items": [
        {"icon": "trash", "tab": None,
         "uk": ("Delete видаляє будь-що", "Вибраний кліп, фото, текст, накладку чи звук. На єдиному кліпі Delete прибирає відео і лишає звук."),
         "ru": ("Delete удаляет что угодно", "Выбранный клип, фото, текст, наложение или звук. На единственном клипе Delete убирает видео и оставляет звук."),
         "en": ("Delete removes anything", "The selected clip, photo, text, overlay or sound. On the only clip, Delete removes the video and keeps the sound.")},
        {"icon": "cut", "tab": None,
         "uk": ("Звук ріжеться і обрізається", "S — розрізати звук по повзунку, тягни краї звуку — обрізати, зайве — Delete. «Тільки звук» на кліпі прибирає картинку."),
         "ru": ("Звук режется и обрезается", "S — разрезать звук по ползунку, тяни края звука — обрезать, лишнее — Delete. «Только звук» на клипе убирает картинку."),
         "en": ("Cut and trim sounds", "S splits a sound at the playhead, drag its edges to trim, Delete removes a piece. “Audio only” on a clip removes the picture.")},
        {"icon": "video", "tab": "general",
         "uk": ("Редактор з меню програми", "Кнопки «Відкрити редактор» і «Мої монтажі» — прямо на першій вкладці меню."),
         "ru": ("Редактор из меню программы", "Кнопки «Открыть редактор» и «Мои монтажи» — прямо на первой вкладке меню."),
         "en": ("Editor from the app menu", "“Open editor” and “My edits” buttons right on the first tab of the menu.")},
        {"icon": "wrench", "tab": None,
         "uk": ("Назви не вилазять", "Підписи звуків, накладок і тексту на доріжці обрізаються під ширину блока."),
         "ru": ("Названия не вылезают", "Подписи звуков, наложений и текста на дорожке обрезаются под ширину блока."),
         "en": ("Labels fit", "Sound, overlay and text labels on the timeline are cut to the block width.")},
    ]},
    {"v": "2.8", "date": "2026-11-18 12:00", "items": [
        {"icon": "bolt", "tab": "gpu",
         "uk": ("Усе в 2–5 разів швидше", "Відеокарта NVIDIA тепер і декодує, і зменшує кадр, і кодує — кадри не ганяються через процесор. MP3 удвічі швидше."),
         "ru": ("Всё в 2–5 раз быстрее", "Видеокарта NVIDIA теперь и декодирует, и уменьшает кадр, и кодирует — кадры не гоняются через процессор. MP3 вдвое быстрее."),
         "en": ("Everything 2–5× faster", "The NVIDIA card now decodes, scales and encodes — frames never go through the CPU. MP3 is 2× faster.")},
        {"icon": "mic", "tab": None,
         "uk": ("Запис голосу", "Кнопка мікрофона (або R) у редакторі: відео грає, ти говориш — запис лягає на доріжку з того ж місця. ПКМ — вибрати мікрофон."),
         "ru": ("Запись голоса", "Кнопка микрофона (или R) в редакторе: видео играет, ты говоришь — запись ложится на дорожку с того же места. ПКМ — выбрать микрофон."),
         "en": ("Voice recording", "The mic button (or R) in the editor: the video plays while you talk, the recording lands on the track. Right-click to pick a mic.")},
        {"icon": "video", "tab": None,
         "uk": ("Мої монтажі — Ctrl+Alt+E", "Усе збережене з редактора лежить у «Відео → Discord Auto-Compress». Ctrl+Alt+E — галерея: клік вставляє в Discord, — змонтувати знову, «Новий монтаж» — редактор для будь-якого відео."),
         "ru": ("Мои монтажи — Ctrl+Alt+E", "Всё сохранённое из редактора лежит в «Видео → Discord Auto-Compress». Ctrl+Alt+E — галерея: клик вставляет в Discord, — смонтировать снова, «Новый монтаж» — редактор для любого видео."),
         "en": ("My edits — Ctrl+Alt+E", "Everything you save from the editor goes to “Videos → Discord Auto-Compress”. Ctrl+Alt+E opens the gallery: click to paste into Discord, to edit again, “New edit” for any video.")},
    ]},
    {"v": "2.7.2", "date": "2026-11-17 11:19", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Довгі відео в малий розмір", "Серія на 30 хв тепер влазить і в 16 МБ: звук сам стає легшим (моно), кадр — менше. «Готово» лише тоді, коли файл справді під лімітом."),
         "ru": ("Длинные видео в малый размер", "Серия на 30 мин теперь влезает и в 16 МБ: звук сам становится легче (моно), кадр — меньше. «Готово» только когда файл реально под лимитом."),
         "en": ("Long videos into small sizes", "A 30-min episode now fits even 16 MB: lighter (mono) sound, smaller frame. “Done” only when the file is really under the limit.")},
        {"icon": "edit", "tab": None,
         "uk": ("Свій розмір — будь-який", "Можна ввести й менше за ліміт із налаштувань (від 0.5 МБ)."),
         "ru": ("Свой размер — любой", "Можно ввести и меньше лимита из настроек (от 0.5 МБ)."),
         "en": ("Any custom size", "You can enter less than your limit too (from 0.5 MB).")},
    ]},
    {"v": "2.7", "date": "2026-11-16 18:50", "items": [
        {"icon": "sound", "tab": None,
         "uk": ("Чесна гучність", "Понад 300% — у децибелах, аж до +888 dB (справжнє підсилення). Під повзунком видно, до скількох звук ще чистий."),
         "ru": ("Честная громкость", "Выше 300% — в децибелах, вплоть до +888 dB (настоящее усиление). Под ползунком видно, до скольких звук ещё чистый."),
         "en": ("Honest volume", "Above 300% it's shown in decibels, up to +888 dB (real gain). Below the slider: how far it stays clean.")},
        {"icon": "play", "tab": None,
         "uk": ("Зміни чути одразу", "Міняєш звук чи ефекти під час програвання — воно саме продовжується з новими налаштуваннями."),
         "ru": ("Изменения слышно сразу", "Меняешь звук или эффекты во время воспроизведения — оно само продолжается с новыми настройками."),
         "en": ("Changes are heard instantly", "Change the sound or effects while playing — playback continues with the new settings.")},
        {"icon": "wrench", "tab": None,
         "uk": ("Моно-звук без втрат", "Звук з моно-відео більше не стає тихішим на 3 dB."),
         "ru": ("Моно-звук без потерь", "Звук из моно-видео больше не становится тише на 3 dB."),
         "en": ("Mono sound fixed", "Sound from mono videos no longer gets 3 dB quieter.")},
    ]},
    {"v": "2.6", "date": "2026-11-16 18:35", "items": [
        {"icon": "audio", "tab": None,
         "uk": ("Зберегти тільки звук", "Кнопка формату біля «Зберегти»: відео (MP4), тільки звук (MP3) або GIF."),
         "ru": ("Сохранить только звук", "Кнопка формата возле «Сохранить»: видео (MP4), только звук (MP3) или GIF."),
         "en": ("Save audio only", "Format button next to “Save”: video (MP4), audio only (MP3) or GIF.")},
        {"icon": "sliders", "tab": None,
         "uk": ("Ефекти звуку", "Slowed + Reverb, Nightcore, бас-буст, earrape, 8D, телефон, під водою, луна, тон і реверб."),
         "ru": ("Эффекты звука", "Slowed + Reverb, Nightcore, басс-буст, earrape, 8D, телефон, под водой, эхо, тон и реверб."),
         "en": ("Sound effects", "Slowed + Reverb, Nightcore, bass boost, earrape, 8D, phone, underwater, echo, pitch and reverb.")},
        {"icon": "warn", "tab": None,
         "uk": ("Гучність до 10000%", "Експериментально — для угару. Права половина повзунка гучності."),
         "ru": ("Громкость до 10000%", "Экспериментально — для угара. Правая половина ползунка громкости."),
         "en": ("Volume up to 10000%", "Experimental — just for fun. The right half of the volume slider.")},
    ]},
    {"v": "2.5", "date": "2026-11-16 18:13", "items": [
        {"icon": "bolt", "tab": "gpu",
         "uk": ("Редактор зберігає втричі швидше", "Весь монтаж — один прохід: відеокарта і декодує, і кодує, ефекти рахуються одразу в потрібному розмірі."),
         "ru": ("Редактор сохраняет втрое быстрее", "Весь монтаж — один проход: видеокарта и декодирует, и кодирует, эффекты считаются сразу в нужном размере."),
         "en": ("Editor saves 3× faster", "The whole edit in one pass: the graphics card decodes and encodes, effects render at the final size.")},
    ]},
    {"v": "2.4.1", "date": "2026-11-16 17:23", "items": [
        {"icon": "wrench", "tab": None,
         "uk": ("Панель налаштувань — за кнопкою", "Права панель редактора схована, відкривається кнопкою з шестернею (або клавішею P) — плеєр став більшим."),
         "ru": ("Панель настроек — по кнопке", "Правая панель редактора скрыта, открывается кнопкой с шестерёнкой (или клавишей P) — плеер стал больше."),
         "en": ("Settings panel on demand", "The editor's right panel is hidden; open it with the gear button (or P) — the player is bigger.")},
    ]},
    {"v": "2.4", "date": "2026-11-16 17:12", "items": [
        {"icon": "frame", "tab": None,
         "uk": ("Формат кадру", "9:16 для TikTok / Shorts / Reels, 1:1, 4:5, 16:9 — кнопка вгорі редактора."),
         "ru": ("Формат кадра", "9:16 для TikTok / Shorts / Reels, 1:1, 4:5, 16:9 — кнопка вверху редактора."),
         "en": ("Frame format", "9:16 for TikTok / Shorts / Reels, 1:1, 4:5, 16:9 — the button at the top of the editor.")},
        {"icon": "sparkle", "tab": None,
         "uk": ("Розмитий фон", "Замість чорних смуг — те саме відео, розмите на весь кадр, як у CapCut."),
         "ru": ("Размытый фон", "Вместо чёрных полос — то же видео, размытое на весь кадр, как в CapCut."),
         "en": ("Blurred background", "Instead of black bars — the same video blurred to fill the frame, like CapCut.")},
        {"icon": "sparkle", "tab": None,
         "uk": ("Переходи між кліпами", "Клікни «+» на стику кліпів: розчинення, через чорне/біле, зсув, шторка, коло, наближення, пікселі, радар."),
         "ru": ("Переходы между клипами", "Кликни «+» на стыке клипов: растворение, через чёрное/белое, сдвиг, шторка, круг, приближение, пиксели, радар."),
         "en": ("Transitions between clips", "Click “+” where two clips meet: dissolve, dip to black/white, slide, wipe, circle, zoom, pixelate, radial.")},
    ]},
    {"v": "2.3", "date": "2026-11-16 16:32", "items": [
        {"icon": "text", "tab": None,
         "uk": ("Текст на відео", "Кнопка «T»: титри з обведенням, фоном чи тінню, 7 кольорів, плавна поява. Тягни текст прямо на відео."),
         "ru": ("Текст на видео", "Кнопка «T»: титры с обводкой, фоном или тенью, 7 цветов, плавное появление. Тяни текст прямо на видео."),
         "en": ("Text on video", "The “T” button: titles with outline, box or shadow, 7 colors, fade in/out. Drag the text right on the video.")},
        {"icon": "palette", "tab": None,
         "uk": ("Панель властивостей", "Справа, як у CapCut: гучність, плавна поява/зникнення, фільтри (Ч/Б, Тепло, Вінтаж…), яскравість, контраст, поворот, дзеркало."),
         "ru": ("Панель свойств", "Справа, как в CapCut: громкость, плавное появление/исчезновение, фильтры (Ч/Б, Тепло, Винтаж…), яркость, контраст, поворот, зеркало."),
         "en": ("Properties panel", "On the right, like CapCut: volume, fade in/out, filters (B&W, Warm, Vintage…), brightness, contrast, rotate, mirror.")},
        {"icon": "play", "tab": None,
         "uk": ("Відтворення = результат", "Під час програвання видно накладки, текст, фільтри й швидкість, чути додані звуки."),
         "ru": ("Воспроизведение = результат", "Во время воспроизведения видны наложения, текст, фильтры и скорость, слышны добавленные звуки."),
         "en": ("Playback = result", "Playback now shows overlays, text, filters and speed, and plays the added sounds.")},
        {"icon": "layers", "tab": None,
         "uk": ("Прозорість накладок", "Накладки можна зробити напівпрозорими і вибирати кліком прямо на відео."),
         "ru": ("Прозрачность наложений", "Наложения можно сделать полупрозрачными и выбирать кликом прямо на видео."),
         "en": ("Overlay opacity", "Overlays can be semi-transparent and are picked by clicking them on the video.")},
    ]},
    {"v": "2.2", "date": "2026-11-16 16:13", "items": [
        {"icon": "video", "tab": None,
         "uk": ("Новий редактор відео", "Як у CapCut: великий плеєр, лінійка часу, панель інструментів, підказки й гарячі клавіші."),
         "ru": ("Новый редактор видео", "Как в CapCut: большой плеер, линейка времени, панель инструментов, подсказки и горячие клавиши."),
         "en": ("New video editor", "CapCut-style: big player, time ruler, toolbar, tooltips and hotkeys.")},
        {"icon": "search", "tab": None,
         "uk": ("Зум туди, де мишка", "Ctrl+колесо наближає доріжку саме в точці під курсором. Є повзунок зуму і «вмістити все»."),
         "ru": ("Зум туда, где мышка", "Ctrl+колесо приближает дорожку именно в точке под курсором. Есть ползунок зума и «вместить всё»."),
         "en": ("Zoom where the mouse is", "Ctrl+wheel zooms right at the cursor. Plus a zoom slider and “fit all”.")},
        {"icon": "play", "tab": None,
         "uk": ("Плейхед тягнеться мишкою", "Тягни білий повзунок або клікай по лінійці — кадр оновлюється наживо."),
         "ru": ("Плейхед тянется мышкой", "Тяни белый ползунок или кликай по линейке — кадр обновляется вживую."),
         "en": ("Drag the playhead", "Drag the white playhead or click the ruler — the frame updates live.")},
        {"icon": "sparkle", "tab": None,
         "uk": ("Кліпи перетягуються", "Тягни кліп, щоб переставити, або вгору — і він стане накладкою. Блоки липнуть до країв (магніт)."),
         "ru": ("Клипы перетаскиваются", "Тяни клип, чтобы переставить, или вверх — и он станет наложением. Блоки липнут к краям (магнит)."),
         "en": ("Drag clips around", "Drag a clip to reorder it, or up to make it an overlay. Blocks snap to edges.")},
    ]},
    {"v": "2.1", "date": "2026-11-01 19:46", "items": [
        {"icon": "bolt", "tab": "gpu",
         "uk": ("Стиснення на відеокарті", "NVIDIA / Intel / AMD — у 2–4 рази швидше. Тест сам знайде найшвидший спосіб."),
         "ru": ("Сжатие на видеокарте", "NVIDIA / Intel / AMD — в 2–4 раза быстрее. Тест сам найдёт самый быстрый способ."),
         "en": ("Compression on the graphics card", "NVIDIA / Intel / AMD — 2–4× faster. A test finds the fastest way for you.")},
        {"icon": "sound", "tab": "media",
         "uk": ("Сповіщення «Готово»", "Якщо пішов з Discord, поки йде стиснення, Windows покаже, що все готово."),
         "ru": ("Уведомление «Готово»", "Если ушёл из Discord во время сжатия, Windows покажет, что всё готово."),
         "en": ("“Done” notification", "Left Discord while compressing? Windows tells you when it's ready.")},
        {"icon": "wrench", "tab": "about",
         "uk": ("Звіт про помилку", "Одна кнопка збирає все потрібне у файл — просто встав його в Discord."),
         "ru": ("Отчёт об ошибке", "Одна кнопка собирает всё нужное в файл — просто вставь его в Discord."),
         "en": ("Bug report", "One button gathers everything into a file — just paste it into Discord.")},
        {"icon": "sparkle", "tab": "whatsnew",
         "uk": ("Що нового", "Після кожного оновлення програма сама показує, що змінилось."),
         "ru": ("Что нового", "После каждого обновления программа сама показывает, что изменилось."),
         "en": ("What's new", "After every update the app shows what changed.")},
        {"icon": "wrench", "tab": None,
         "uk": ("Виправлено зависання", "Вікно більше не зависає, коли курсор над кнопкою."),
         "ru": ("Исправлено зависание", "Окно больше не зависает, когда курсор над кнопкой."),
         "en": ("Freeze fixed", "The window no longer freezes when the cursor is over a button.")},
    ]},
    {"v": "2.0", "date": "2026-11-01 19:25", "items": [
        {"icon": "palette", "tab": "general",
         "uk": ("Новий дизайн", "Градієнти, перемикачі, кільце прогресу з таймером, плавні анімації."),
         "ru": ("Новый дизайн", "Градиенты, переключатели, кольцо прогресса с таймером, плавные анимации."),
         "en": ("New design", "Gradients, toggles, a progress ring with time left, smooth animations.")},
        {"icon": "moon", "tab": "appearance",
         "uk": ("Тема Midnight", "Четверта тема — глибока ніч з неоновим градієнтом."),
         "ru": ("Тема Midnight", "Четвёртая тема — глубокая ночь с неоновым градиентом."),
         "en": ("Midnight theme", "A fourth theme — deep night with a neon gradient.")},
        {"icon": "video", "tab": None,
         "uk": ("Відео з OBS і телефонів", "Тепер завжди програються в Discord (раніше бував чорний екран)."),
         "ru": ("Видео из OBS и телефонов", "Теперь всегда проигрываются в Discord (раньше бывал чёрный экран)."),
         "en": ("Videos from OBS and phones", "Now always play in Discord (they used to show a black screen).")},
        {"icon": "frame", "tab": None,
         "uk": ("Вертикальні відео", "Стискаються з такою ж якістю, як горизонтальні."),
         "ru": ("Вертикальные видео", "Сжимаются с таким же качеством, как горизонтальные."),
         "en": ("Vertical videos", "Keep the same quality as landscape ones.")},
        {"icon": "globe", "tab": "appearance",
         "uk": ("Усе перекладено", "Редактор і всі повідомлення — українською, російською й англійською."),
         "ru": ("Всё переведено", "Редактор и все сообщения — на украинском, русском и английском."),
         "en": ("Fully translated", "The editor and every message in Ukrainian, Russian and English.")},
    ]},
]

VERSION = CHANGES[0]["v"]
RELEASED = CHANGES[0]["date"]


def release_url(v=None):
    return f"{REPO_URL}/releases/tag/v{v or VERSION}"


def current():
    """Записи без невдалих (тих, що пізніше замінено)."""
    return [e for e in CHANGES if not e.get("replaced")]


def failed():
    """Невдалі оновлення: їхнє рішення пізніше замінила інша версія (поле replaced)."""
    return [e for e in CHANGES if e.get("replaced")]


def since(old_v, cap=12):
    """Усі записи, новіші за old_v (від найновішого), без невдалих. old_v невідома — останні cap."""
    out = []
    for e in CHANGES:
        if e["v"] == old_v:
            return out or current()[:1]
        if not e.get("replaced"):
            out.append(e)
    return current()[:cap] if not old_v else out[:cap]


def items(entry, lang):
    """[(icon, title, desc, tab), ...] мовою lang."""
    out = []
    for it in entry["items"]:
        title, desc = it.get(lang) or it["en"]
        out.append((it["icon"], title, desc, it.get("tab")))
    return out


def fmt_date(date, lang_tr=None):
    """'2026-11-01 20:30' -> ('01.11.2026', '20:30')."""
    try:
        d, t = date.split()
        y, m, dd = d.split("-")
        return f"{dd}.{m}.{y}", t
    except ValueError:
        return date, ""
