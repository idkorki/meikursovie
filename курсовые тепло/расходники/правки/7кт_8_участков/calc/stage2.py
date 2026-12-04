import sys; sys.path.insert(0,'/home/user/meikursovie/инструменты')
from pravki import Doc, build_pdf, fix_toc
d=Doc('out/stage1.docx')
d.replace_image(5,'calc/fig1_new.png')
for k in [60,61,62,63,64,65,66,67,73,74,75,76,77,78,83,84,85,87,88,89,90,91,92,93]:
    d.replace_image(k,f'eq/new{k}.png')
d.replace_image(79,'calc/piezo_new.png',keep_width=True)
d.replace_image(99,'calc/img99_new.png',keep_width=True)
OUT='out/Курсовая_Теплоснабжение_Кострома_Пономарёв.docx'
d.save(OUT)
pdf=build_pdf(OUT); print(fix_toc(OUT,pdf)); pdf=build_pdf(OUT); print(pdf)
