# Реестр источников — ЛР №14, вариант 2

| Изображение | Источник | Статус и использование |
| --- | --- | --- |
| Кацусика Хокусай, «Большая волна в Канагаве», ок. 1830–1832 | [Конкретная репродукция Wikimedia Commons](https://commons.wikimedia.org/wiki/File:Tsunami_by_hokusai_19th_century.jpg) | Public Domain Mark 1.0. Референс цвета и фактуры. |
| Афиша фестиваля робототехники | [SD Turbo на использованной ревизии](https://huggingface.co/stabilityai/sd-turbo/tree/b261bac6fd2cf515557d5d0707481eafa0485ec2) | Сгенерировано с применением ИИ по брифу 1 ЛР 5, seed 101. Учебное применение по [Stability AI Community License Agreement](https://huggingface.co/stabilityai/sd-turbo/blob/b261bac6fd2cf515557d5d0707481eafa0485ec2/LICENSE.md). |

Веса модели не включаются в материалы работы. Персональные данные не используются.

## Привязка источников к входам расчёта

| Материал | Сохранённый файл | Где сверить |
| --- | --- | --- |
| Исходная афиша SD Turbo | [content_c1.png](../artifacts/engee/content_c1.png) | Поля source и files в [паспорте](../artifacts/engee/results_v02.json). Там записаны запрос, ревизия и SHA-256 входа. |
| Цифровая репродукция гравюры | [style_hokusai.jpg](../artifacts/engee/style_hokusai.jpg) | Поля source.commons и source.reference_file в том же паспорте. Использованный файл имеет отдельный SHA-256. |
| Входы после предобработки | [content192.png](../artifacts/engee/content192.png), [style192.png](../artifacts/engee/style192.png) | Показывают область, которая вошла в перенос. Оба входа приведены к одному размеру для всех четырёх прогонов. |
