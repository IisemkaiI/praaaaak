from docx import Document
from docx.shared import Cm, Pt
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_TAB_ALIGNMENT, WD_TAB_LEADER
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from pathlib import Path
import json

OUT = Path(r'C:\Users\azizo\Downloads')
PROJECT = OUT / 'практика'
TEMP = Path(r'C:\Users\azizo\AppData\Local\Temp\report2_authoring')
TEMP.mkdir(parents=True, exist_ok=True)


def set_font(run, size=14, bold=None, italic=None):
    run.font.name = 'Times New Roman'
    run._element.rPr.rFonts.set(qn('w:eastAsia'), 'Times New Roman')
    run._element.rPr.rFonts.set(qn('w:cs'), 'Times New Roman')
    run.font.size = Pt(size)
    if bold is not None:
        run.bold = bold
    if italic is not None:
        run.italic = italic
    rpr = run._element.get_or_add_rPr()
    lang = rpr.find(qn('w:lang'))
    if lang is None:
        lang = OxmlElement('w:lang'); rpr.append(lang)
    lang.set(qn('w:val'), 'ru-RU')


def add_page_field(p):
    r = p.add_run(); set_font(r, 12)
    begin = OxmlElement('w:fldChar'); begin.set(qn('w:fldCharType'), 'begin')
    instr = OxmlElement('w:instrText'); instr.set(qn('xml:space'), 'preserve'); instr.text = ' PAGE '
    separate = OxmlElement('w:fldChar'); separate.set(qn('w:fldCharType'), 'separate')
    value = OxmlElement('w:t'); value.text = '2'
    end = OxmlElement('w:fldChar'); end.set(qn('w:fldCharType'), 'end')
    for node in (begin, instr, separate, value, end): r._r.append(node)


def setup(doc):
    s = doc.sections[0]
    s.page_width=Cm(21); s.page_height=Cm(29.7)
    s.top_margin=Cm(2.5); s.bottom_margin=Cm(2); s.left_margin=Cm(2.5); s.right_margin=Cm(1)
    s.header_distance=Cm(0); s.footer_distance=Cm(1.27); s.different_first_page_header_footer=True
    n=doc.styles['Normal']; n.font.name='Times New Roman'; n.font.size=Pt(14)
    n._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
    n._element.rPr.rFonts.set(qn('w:cs'),'Times New Roman')
    n.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY
    n.paragraph_format.first_line_indent=Cm(1.25); n.paragraph_format.line_spacing=1.5
    n.paragraph_format.space_after=Pt(4)
    for name in ('Heading 1','Heading 2','Heading 3'):
        h=doc.styles[name]; h.font.name='Times New Roman'; h.font.size=Pt(14); h.font.bold=True
        h._element.rPr.rFonts.set(qn('w:eastAsia'),'Times New Roman')
        h._element.rPr.rFonts.set(qn('w:cs'),'Times New Roman')
        h.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.LEFT
        h.paragraph_format.first_line_indent=Cm(0); h.paragraph_format.line_spacing=1.5
        h.paragraph_format.space_before=Pt(10 if name=='Heading 1' else 8)
        h.paragraph_format.space_after=Pt(6 if name=='Heading 1' else 4)
        h.paragraph_format.keep_with_next=True
    f=s.footer.paragraphs[0]; f.alignment=WD_ALIGN_PARAGRAPH.CENTER
    f.paragraph_format.first_line_indent=Cm(0); f.paragraph_format.space_after=Pt(0)
    add_page_field(f)
    s.first_page_footer.paragraphs[0].text=''
    upd=doc.settings._element.find(qn('w:updateFields'))
    if upd is None: upd=OxmlElement('w:updateFields'); doc.settings._element.append(upd)
    upd.set(qn('w:val'),'true')
    doc.core_properties.author=''
    doc.core_properties.title='Отчёт по учебной практике. Доработка сайта-визитки ИП «Млеко»'


def heading(doc, text, level=1):
    p=doc.add_paragraph(style=f'Heading {level}'); p.add_run(text); return p


def body(doc, text, size=14):
    p=doc.add_paragraph(style='Normal'); set_font(p.add_run(text),size); return p


def bullet(doc, text):
    p=doc.add_paragraph(style='Normal'); p.paragraph_format.left_indent=Cm(.7)
    p.paragraph_format.first_line_indent=Cm(-.45); p.paragraph_format.line_spacing=1.25
    p.paragraph_format.space_after=Pt(2); set_font(p.add_run('– '+text),12); return p


def table_borders(table):
    borders=OxmlElement('w:tblBorders')
    for edge in ('top','left','bottom','right','insideH','insideV'):
        e=OxmlElement('w:'+edge); e.set(qn('w:val'),'single'); e.set(qn('w:sz'),'4')
        e.set(qn('w:color'),'B8B8B8'); borders.append(e)
    table._tbl.tblPr.append(borders)


def add_table(doc, headers, rows, widths, font_size=10):
    t=doc.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.autofit=False
    for c,h in zip(t.rows[0].cells,headers): c.text=h
    for row in rows:
        cells=t.add_row().cells
        for c,v in zip(cells,row): c.text=str(v)
    table_borders(t)
    for ri,row in enumerate(t.rows):
        trpr=row._tr.get_or_add_trPr(); trpr.append(OxmlElement('w:cantSplit'))
        if ri==0:
            rep=OxmlElement('w:tblHeader'); rep.set(qn('w:val'),'true'); trpr.append(rep)
        for ci,c in enumerate(row.cells):
            c.width=Cm(widths[ci]); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            tcpr=c._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd')
            if ri==0: shd.set(qn('w:fill'),'E8E3DE'); tcpr.append(shd)
            mar=OxmlElement('w:tcMar')
            for edge,val in [('top','80'),('start','90'),('bottom','80'),('end','90')]:
                e=OxmlElement('w:'+edge); e.set(qn('w:w'),val); e.set(qn('w:type'),'dxa'); mar.append(e)
            tcpr.append(mar)
            for p in c.paragraphs:
                p.alignment=WD_ALIGN_PARAGRAPH.LEFT; p.paragraph_format.first_line_indent=Cm(0)
                p.paragraph_format.space_after=Pt(0); p.paragraph_format.line_spacing=1.0
                for r in p.runs: set_font(r,font_size,bold=(ri==0))
    return t


def toc_line(doc, text, page, level=0):
    p=doc.add_paragraph(); pf=p.paragraph_format; pf.first_line_indent=Cm(0)
    pf.left_indent=Cm(.5 if level else 0); pf.space_before=Pt(0); pf.space_after=Pt(1); pf.line_spacing=1.0
    pf.tab_stops.add_tab_stop(Cm(17.2),WD_TAB_ALIGNMENT.RIGHT,WD_TAB_LEADER.DOTS)
    set_font(p.add_run(text),12); set_font(p.add_run('\t'+str(page)),12)


report=Document(); setup(report)
p=report.add_paragraph(style='Heading 1'); p.alignment=WD_ALIGN_PARAGRAPH.CENTER
p.paragraph_format.space_before=Pt(0); p.paragraph_format.space_after=Pt(14); set_font(p.add_run('Содержание'),14,True)
toc=[
('Введение',2,0),('1 Анализ исходного состояния проекта',3,0),('1.1 Результат первого этапа',3,1),('1.2 Цель и задачи доработки',3,1),
('2 Адаптация интерфейса для мобильных устройств',4,0),('2.1 Раскрывающееся меню',4,1),
('3 Поиск, фильтрация и цены в каталоге',5,0),('3.1 Поиск по товарам и категориям',5,1),('3.2 Отображение цены в рублях',5,1),
('4 Модели данных и миграция базы',6,0),('4.1 Товары и заявки',6,1),('4.2 SQLite и подготовка PostgreSQL',6,1),
('5 Управление заявками и экспорт CSV',7,0),('5.1 Статусы и фильтрация',7,1),('5.2 Выгрузка обращений',7,1),
('6 Настройки перед размещением сайта',8,0),('6.1 Переменные окружения',8,1),('6.2 Подготовка к Vercel',8,1),
('7 Проверка результата и ограничения',9,0),('Заключение',10,0),('Список использованных источников',11,0),
('Приложение А. Структура базы данных и обработки заявки',12,0),('Приложение Б. Главный экран сайта',13,0),
('Приложение В. Каталог товаров',14,0),('Приложение Г. Форма заявки и контакты',15,0),('Приложение Д. Проверки и структура проекта',16,0)]
for x in toc: toc_line(report,*x)

report.add_page_break(); heading(report,'Введение')
body(report,'В первом отчёте описаны проектирование сайта-визитки ИП Млеко и его базовая реализация на Django. На следующем этапе проект был расширен: посетителю стало удобнее просматривать каталог, а администратору — работать с заявками и ценами. Одновременно подготовлены настройки для дальнейшего переноса сайта на PostgreSQL и размещения в интернете.')
body(report,'Цель второго этапа — улучшить существующее веб-приложение и проверить внесённые изменения. Объект работы — сайт-визитка поставщика молочной продукции для кофеен Твери. Предмет работы — пользовательская навигация, каталог товаров, структура базы данных и инструменты администратора.')
body(report,'Для достижения цели были поставлены задачи: добавить мобильное меню; реализовать поиск по каталогу и фильтр категорий; предусмотреть хранение цены в рублях без заполнения неподтверждённых значений; расширить управление заявками и выгрузку CSV; добавить миграцию модели товара; разделить локальные и производственные параметры; проверить основные сценарии автоматическими проверками и в браузере.')
body(report,'Работа продолжает первый отчёт, поэтому далее рассматриваются прежде всего новые изменения. Фактические контакты, коммерческие цены и данные реального ассортимента не подставлялись: демонстрационные записи помечены как примеры и требуют подтверждения владельца сайта.')

report.add_page_break(); heading(report,'1 Анализ исходного состояния проекта')
heading(report,'1.1 Результат первого этапа',2)
body(report,'К началу второго этапа одностраничный макет уже работал как Django-приложение. Каталог и обращения хранились в SQLite, товары можно было включать и выключать через админ-панель, форма проверяла телефон и согласие посетителя. При этом мобильная навигация отсутствовала: на узком экране шапка скрывала ссылки разделов. Для каталога не было поисковой строки и управления ценой, а заявки нельзя было выгрузить в файл одним действием.')
heading(report,'1.2 Цель и задачи доработки',2)
body(report,'Изучение исходной структуры показало, что доработки можно выполнить в пределах существующего проекта: отдельный интернет-магазин или новый сервер для локальной версии не требовались. Изменения затронули Django-модель Product, представление главной страницы, шаблон, стили, административные действия и настройки проекта. Для сохранения данных была создана новая миграция, а SQLite оставлена вариантом запуска по умолчанию.')
body(report,'Критериями результата стали доступное меню на мобильном экране, корректный поиск по русским названиям, совместная работа текстового запроса и фильтра категории, сохранение пустой цены без выдуманного значения, экспорт только выбранных заявок, а также прохождение системной проверки Django и набора автоматических тестов.')

report.add_page_break(); heading(report,'2 Адаптация интерфейса для мобильных устройств')
heading(report,'2.1 Раскрывающееся меню',2)
body(report,'Для экранов шириной менее 1024 пикселей вместо горизонтального списка ссылок показывается кнопка меню. Её основой стал HTML-элемент details с кнопкой summary. Такой вариант сохраняет работоспособность без JavaScript: браузер сам открывает и закрывает список ссылок и сообщает его состояние вспомогательным технологиям. При ширине от 1024 пикселей возвращается обычная навигация в одну строку.')
body(report,'В меню перенесены ссылки на разделы «О компании», «Преимущества», «Ассортимент», «Доставка» и «Контакты». Небольшой скрипт закрывает список после перехода по ссылке и при нажатии Escape; при закрытии клавиатурой фокус возвращается на кнопку. Для экранов до 480 пикселей шапка уплотняется, подпись владельца скрывается, а кнопка заявки получает короткую надпись «Заявка».')
heading(report,'2.2 Проверка переходов',2)
body(report,'Мобильный вариант был просмотрен в окне шириной 390 пикселей. Проверено, что кнопка раскрывает список, ссылка переводит на нужный раздел и после перехода меню закрывается. Автоматический тест подтверждает наличие блока мобильной навигации в сформированной странице; проверка на реальных телефонах отдельно не проводилась.')

report.add_page_break(); heading(report,'3 Поиск, фильтрация и цены в каталоге')
heading(report,'3.1 Поиск по товарам и категориям',2)
body(report,'В блок каталога добавлена GET-форма с текстовым запросом и выбором категории. Сервер ищет совпадения в названии, бренде и объёме. Категорию можно применить одновременно с запросом. Представление ограничивает длину вводимого текста ста символами, принимает только известные коды категорий и возвращает число найденных позиций. Если совпадений нет, посетитель видит сообщение и ссылку для сброса условий.')
body(report,'Для SQLite предусмотрена отдельная обработка запроса через Unicode casefold. Встроенное сравнение SQLite не обеспечивает надёжный поиск русских букв без учёта регистра, поэтому обычный запрос «сироп» не находил заголовок «Сироп ванильный». После исправления на демонстрационном каталоге запрос «сироп» показывает пять позиций. При использовании PostgreSQL применяется ORM-фильтр Django icontains.')
heading(report,'3.2 Отображение цены в рублях',2)
body(report,'В карточке товара можно задать цену в рублях. Она хранится как десятичное значение с двумя знаками после запятой; проверка модели не допускает цену меньше одной копейки. Поле оставлено необязательным. Если владелец ещё не внёс подтверждённую стоимость, сайт продолжает показывать «Цена по запросу». Это позволяет подготовить каталог без публикации придуманных цен.')
body(report,'После заполнения поля шаблон выводит сумму со знаком ₽ и разделением разрядов. Цены для демонстрационных товаров не назначались. Для управления достаточно открыть товар в Django Admin, заполнить поле «Цена, ₽» и сохранить карточку; новая схема базы создаётся миграцией 0002_product_price.')

report.add_page_break(); heading(report,'4 Модели данных и миграция базы')
heading(report,'4.1 Товары и заявки',2)
body(report,'Модель Product описывает позицию каталога: категорию, название, бренд, объём, ссылку на изображение, цену, отметку демонстрационного товара, публикацию и порядок сортировки. Поле price допускает NULL, поэтому старые записи остаются действительными без массового заполнения цен. Модель Lead хранит имя, телефон, название заведения, комментарий, выбранный товар, согласие, статус и время создания обращения.')
body(report,'Между Lead и Product нет внешнего ключа: выбранная позиция заявки хранится в виде текста. Для текущей формы это упрощает отправку обращения, но название товара не обновится автоматически, если карточку переименовать. При дальнейшем развитии проекта можно заменить строку связью ForeignKey или хранить отдельный снимок названия в заявке.')
heading(report,'4.2 SQLite и подготовка PostgreSQL',2)
body(report,'Локальный запуск продолжает использовать файл db.sqlite3. Миграция 0002_product_price добавляет в таблицу Product nullable-поле цены и была применена к локальной базе. Миграция меняет структуру таблицы, но не переносит товары или заявки в другую базу. Для публикации настройки читают DATABASE_URL и выбирают PostgreSQL; без этой переменной используется SQLite. Для подключения PostgreSQL добавлен драйвер psycopg [2; 3].')
body(report,'Проверка модели подтвердила, что добавление цены не требует пересоздания существующих товаров. Старые позиции получили пустое значение и продолжают выводиться на сайте. Схема сущностей и путь записи заявки приведены в приложении А.')

report.add_page_break(); heading(report,'5 Управление заявками и экспорт CSV')
heading(report,'5.1 Статусы и фильтрация',2)
body(report,'В админ-панели заявок сохранён фильтр по статусу и добавлена навигация по дате создания. Сотрудник может выбрать несколько обращений и одним действием перевести их в состояние «В работе» или «Обработана». Это сокращает повторяющиеся изменения карточек при разборе очереди. Сами допустимые статусы задаются моделью Lead: новая заявка, в работе и обработана.')
heading(report,'5.2 Выгрузка выбранных обращений',2)
body(report,'Добавлено действие экспорта выбранных строк в файл CSV. В выгрузку входят дата создания, имя, телефон, заведение, интересующий товар, комментарий, отметка согласия и статус. Файл формируется в UTF-8 с BOM, чтобы русские заголовки корректно открывались в распространённых табличных редакторах. Экспорт доступен через админ-панель для пользователей, имеющих право просмотра заявок.')
body(report,'Перед записью ячеек проверяется начало значения. Если текст похож на формулу табличного редактора и начинается с =, +, - или @, перед ним ставится апостроф. Это предотвращает исполнение введённого посетителем текста как формулы при открытии CSV. Тест проверяет заголовки файла и нейтрализацию значений с формулоподобным содержимым.')
body(report,'CSV содержит контактные данные заявителей, поэтому скачивать его следует только из защищённой административной учётной записи и хранить в соответствии с принятой владельцем сайта политикой обработки данных.')

report.add_page_break(); heading(report,'6 Настройки перед размещением сайта')
heading(report,'6.1 Переменные окружения',2)
body(report,'Настройки Django разделены между локальным и будущим производственным запуском. DJANGO_SECRET_KEY, DJANGO_DEBUG, DJANGO_ALLOWED_HOSTS и DJANGO_CSRF_TRUSTED_ORIGINS читаются из переменных окружения; локально можно использовать файл .env.local, который исключён из Git. В режиме DEBUG=0 приложение требует отдельный секретный ключ, включает secure cookies и перенаправление HTTP на HTTPS. Путь STATIC_ROOT подготовлен для сбора статических файлов при сборке.')
body(report,'Значение HSTS оставлено равным нулю до подтверждения постоянного домена и HTTPS. При проверке production-настроек остаётся предупреждение Django W004; после настройки постоянного HTTPS-домена следует задать DJANGO_SECURE_HSTS_SECONDS и повторить проверку.')
heading(report,'6.2 Подготовка к Vercel',2)
body(report,'Документация Vercel описывает запуск Django через Python runtime и обнаружение проекта по manage.py с чтением WSGI_APPLICATION [4]. Для постоянного хранения заявок потребуется подключить PostgreSQL, сохранить DATABASE_URL и остальные секреты в настройках проекта, затем выполнить manage.py migrate и создать администратора. SQLite-файл не является автоматически перенесённой production-базой; реальные записи в PostgreSQL пока не копировались [5].')
body(report,'Проект ещё не опубликован на Vercel: не созданы удалённая база, публичный домен и учётная запись администратора для хостинга. Пошаговая последовательность подготовки сохранена в DEPLOYMENT_VERCEL.md. После публикации нужно проверить загрузку стилей, форму и запись заявки в постоянную базу.')

report.add_page_break(); heading(report,'7 Проверка результата и ограничения')
heading(report,'7.1 Автоматические и ручные проверки',2)
body(report,'Команда python manage.py check завершилась без замечаний. Запуск python manage.py test выполнил семь тестов: поиск по кириллице без учёта регистра, поиск по бренду вместе с фильтром категории, пустую выдачу, наличие мобильной навигации, необязательную цену, массовую смену статусов и безопасный CSV-экспорт. Все семь проверок прошли.')
body(report,'В браузере был просмотрен мобильный экран шириной 390 пикселей и работа меню. Отдельно проверен поиск «сироп» по локальному демонстрационному каталогу: показаны пять карточек. Production-конфигурация проверена без подключения к реальной PostgreSQL: настройки выбирают её при наличии DATABASE_URL, а локально сохраняют SQLite.')
heading(report,'7.2 Ограничения результата',2)
body(report,'В каталоге остаются демонстрационные позиции, неподтверждённые изображения и незаполненные цены. Контактные данные обозначены как уточняемые, а текст политики конфиденциальности требует утверждения владельцем. Письма и сообщения в мессенджеры не отправляются. Проверка на реальных мобильных устройствах, миграция фактических данных в PostgreSQL и публикация сайта не выполнялись.')
body(report,'Перед эксплуатацией владелец должен подтвердить ассортимент и цены, внести контактные данные, согласовать политику, подключить PostgreSQL и проверить обработку обращений на производственном домене. Административный CSV-файл следует считать содержащим персональные данные.')

report.add_page_break(); heading(report,'Заключение')
body(report,'Во втором этапе сайт-визитка получил мобильную навигацию, поиск по каталогу и фильтр категорий. Для локальной SQLite исправлена чувствительность русскоязычного поиска к регистру. В модель товара добавлена необязательная цена в рублях, а в админ-панели заявок доступны массовая смена статуса и CSV-экспорт с защитой формулоподобных ячеек.')
body(report,'Обновление базы оформлено миграцией и применено к локальному db.sqlite3. Семь автоматических проверок прошли, а базовая системная проверка Django не выявила замечаний. Настройки проекта подготовлены к PostgreSQL и Vercel, однако фактическое размещение и перенос данных остаются следующими шагами.')
body(report,'Результат позволяет продолжать развитие проекта без смены его основы. Для перехода к реальной работе нужно заменить демонстрационный ассортимент, внести утверждённые цены и контакты, подключить постоянную базу и подтвердить безопасность обработки заявок.')

report.add_page_break(); heading(report,'Список использованных источников')
refs=[
'[1] Техническое задание для производственной практики. Разработка сайта-визитки для ИП Млеко Анны Дмитриевны. 8 с.',
'[2] Django documentation, version 5.2. Model field reference. URL: https://docs.djangoproject.com/en/5.2/ref/models/fields/ (дата обращения: 17.12.2026).',
'[3] Django documentation, version 5.2. Migrations. URL: https://docs.djangoproject.com/en/5.2/topics/migrations/ (дата обращения: 17.12.2026).',
'[4] Vercel. Deploy a Django app on Vercel. URL: https://vercel.com/docs/frameworks/full-stack/django (дата обращения: 17.12.2026).',
'[5] Vercel. Storage on Vercel Marketplace. URL: https://vercel.com/docs/marketplace-storage (дата обращения: 17.12.2026).',
'[6] Документация проекта ИП «Млеко»: README.md, модели и административные настройки Django. Локальные материалы проекта.' ]
for item in refs:
    p=report.add_paragraph(style='Normal'); p.paragraph_format.first_line_indent=Cm(0); p.paragraph_format.line_spacing=1.25; p.paragraph_format.space_after=Pt(8)
    set_font(p.add_run(item),12)

report.add_page_break(); heading(report,'Приложение А. Структура базы данных и обработки заявки')
body(report,'В проекте используются две основные сущности: товар каталога Product и обращение посетителя Lead. Товар содержит название, категорию, описание, бренд, объём, изображение, признак публикации и необязательную цену. Заявка хранит имя, телефон, название кофейни, интересующий товар в виде текста, комментарий, согласие на обработку данных, дату создания и статус. Связь между заявкой и товаром намеренно не задана: посетитель может оставить свободный комментарий или запросить несколько позиций.',12)
add_table(report,['Сущность','Основные поля','Назначение'],[
('Product','title, category, brand, volume, price, is_active','Публикация позиции каталога; цена может быть пустой.'),
('Lead','name, phone, cafe_name, product_interest, comment, status, created_at','Хранение обращения и его дальнейшая обработка администратором.')],[2.5,6.1,7.3],10)
body(report,'Локальная версия использует SQLite. При настройке DATABASE_URL приложение выбирает PostgreSQL; сама переменная не переносит записи из SQLite. Для нового окружения отдельно выполняются миграции, создание учётной записи администратора и ввод утверждённых данных.',12)
heading(report,'Последовательность обработки',2)
for line in ['Посетитель выбирает товар или открывает форму связи.','Заполняет контактные поля и подтверждает согласие.','Сервер проверяет обязательные значения и сохраняет запись Lead.','Администратор просматривает обращение, меняет статус и при необходимости выгружает выбранные записи в CSV.']:
    bullet(report,line)

screens=[
 ('Б','Главный экран сайта',Path(r'C:\Users\azizo\AppData\Local\Temp\codex-clipboard-50fb6387-174d-47d4-b107-76fad5a42075.png'),13,
  'На главном экране показаны название поставщика, краткое предложение для кофеен, кнопки заявки и связи, а также ключевые преимущества: опыт работы, доставка по Твери, постоплата постоянным партнёрам и ассортимент.'),
 ('В','Каталог товаров',Path(r'C:\Users\azizo\AppData\Local\Temp\codex-clipboard-f27a868f-ff8e-49a5-a379-4e9255463bc1.png'),14,
  'Каталог демонстрирует строку поиска, выбор категории и карточки товаров. Цены не публикуются без подтверждённых коммерческих данных; стоимость уточняется при обращении.'),
 ('Г','Форма заявки и контакты',Path(r'C:\Users\azizo\AppData\Local\Temp\codex-clipboard-d3d5c9ab-90ae-4c71-a00e-10f913f85791.png'),15,
  'Форма собирает имя, телефон, название кофейни и комментарий. Контактные каналы, кроме города, отмечены как уточняемые, поэтому перед публикацией их необходимо заполнить.')]
for letter,title,img,page,caption in screens:
    report.add_page_break(); heading(report,f'Приложение {letter}. {title}')
    if img.exists():
        p=report.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Cm(0); p.add_run().add_picture(str(img),width=Cm(16.5))
    else:
        body(report,'Скриншот для данного приложения не найден в исходных материалах.',12)
    p=report.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY; p.paragraph_format.first_line_indent=Cm(0); p.paragraph_format.space_before=Pt(8); set_font(p.add_run(caption),11)

report.add_page_break(); heading(report,'Приложение Д. Проверки и структура проекта')
add_table(report,['Проверка','Результат'],[
('python manage.py check','Завершилась без замечаний.'),
('python manage.py test','Пройдены 7 тестов.'),
('Поиск и фильтрация','Проверены кириллица без учёта регистра, бренд, категория и пустая выдача.'),
('Заявки и CSV','Проверены массовая смена статуса, выгрузка и нейтрализация значений, похожих на формулы.'),
('Проверка production','Django W004 для HSTS остаётся до задания постоянного HTTPS-домена.')],[5.3,10.6],10)
body(report,'Ключевые файлы проекта: mlekosite/settings.py — конфигурация и выбор базы; siteapp/models.py — модели товара и заявки; siteapp/views.py — обработка страниц и экспорта; siteapp/admin.py — интерфейс администратора; siteapp/templates — HTML-шаблоны; siteapp/static — стили и JavaScript; siteapp/migrations/0002_product_price.py — изменение модели цены. Запуск локальной версии выполняется командой python manage.py runserver после установки зависимостей и применения миграций.',12)
body(report,'Для публикации на Vercel остаётся создать и подключить постоянную PostgreSQL, настроить секреты и домен, применить миграции, создать администратора и проверить запись заявок в production. Пароли в отчёт не включаются; учётная запись администратора создаётся владельцем непосредственно в целевом окружении.',12)

report_path=OUT/'Отчет_по_учебной_практике_2_доработка_сайта.docx'
report.save(report_path)

task=Document(); setup(task)
task.core_properties.title='Индивидуальное задание на учебную практику. Второй этап'
p=task.add_paragraph(); p.alignment=WD_ALIGN_PARAGRAPH.CENTER; p.paragraph_format.first_line_indent=Cm(0); set_font(p.add_run('ИНДИВИДУАЛЬНОЕ ЗАДАНИЕ\nна учебную практику (второй этап)'),14,True)
task.add_paragraph(''); task.add_paragraph('')
for line in ['Обучающийся: __________________________________________________________',
             'Группа: ____________________   Специальность: ___________________________',
             'Организация / база практики: разработка сайта-визитки ИП «Млеко»',
             'Сроки практики: _______________________________________________________']:
    p=task.add_paragraph(); p.paragraph_format.first_line_indent=Cm(0); set_font(p.add_run(line),14)
heading(task,'Тема задания',2); body(task,'Доработка сайта-визитки поставщика молочной продукции для кофеен: адаптация интерфейса, развитие каталога, расширение административной работы с обращениями и подготовка проекта к размещению.',12)
heading(task,'Цель работы',2); body(task,'Улучшить существующее веб-приложение на Django, проверить основные пользовательские и административные сценарии, описать структуру данных и определить шаги подготовки к публикации сайта.',12)
heading(task,'Содержание задания',2)
for line in ['Добавить компактное раскрывающееся меню для мобильных экранов.','Реализовать поиск по каталогу и фильтрацию товаров по категории.','Предусмотреть необязательное отображение цены в рублях без внесения неподтверждённых цен.','Описать модели Product и Lead, создать и применить миграцию базы данных.','Расширить административную обработку заявок: фильтрацию по статусу, массовое изменение статуса и экспорт выбранных записей в CSV.','Настроить чтение параметров приложения из переменных окружения и подготовить инструкцию перехода к PostgreSQL и Vercel.','Провести автоматические проверки и оформить второй отчёт с приложениями.']:
    bullet(task,line)
heading(task,'Ожидаемый результат',2); body(task,'Обновлённый исходный проект, документированная схема данных и последовательность обработки заявки, результаты проверок, инструкция по дальнейшей публикации и отчёт с экранными формами сайта.',12)
heading(task,'Отметка о выполнении',2); body(task,'Задание выполнено частично в части подготовки к размещению: сайт и схема PostgreSQL подготовлены, однако фактическое размещение на Vercel и перенос реальных данных не выполнялись.',12)
task.add_paragraph(''); task.add_paragraph('')
for line in ['Руководитель практики: _______________________ /____________________/',
             'Обучающийся: ______________________________ /____________________/',
             'Дата: «____» ______________ 20____ г.']:
    p=task.add_paragraph(); p.paragraph_format.first_line_indent=Cm(0); set_font(p.add_run(line),12)
task_path=OUT/'Индивидуальное_задание_практика_2.docx'; task.save(task_path)
print(report_path)
print(task_path)
