import docx, math, copy, sys
sys.path.insert(0,'/home/user/meikursovie/инструменты')
exec(open('calc/all.py').read().split("if __name__")[0])
exec(open('calc/loss.py').read().split("if __name__")[0])
d=docx.Document('src.docx'); P=d.paragraphs; T=d.tables
f=lambda v,n=2: f'{v:,.{n}f}'.replace(',',' ').replace('.',',')
def setc(cell,text):
    p=cell.paragraphs[0]; rs=[r for r in p.runs if r.text]
    if not rs: p.add_run(text); return
    # keep runs structure only if single-run cell
    rs[0].text=text
    for r in rs[1:]: r.text=''
def delrow(t,i):
    tr=t.rows[i]._tr; tr.getparent().remove(tr)
def para(i,old,new):
    hit=0
    for r in P[i].runs:
        if old in r.text: r.text=r.text.replace(old,new); hit+=1
    assert hit==1,(i,old)
# ---------- text section 1
para(51,'МР-3 – И7, И8, И9, И10; МР-4 – И11, И12','МР-3 – И7, И8, И9; МР-4 – И10, И11, И12')
para(52,('Миновав камеру К7, трасса пересекает границу МР-4 и заканчивается в камере К8. От этой камеры отходят трубы к двум '
 'последним ИТП – И11 и самому удалённому И12 в юго-восточной части района; путь К8 – И12 рассматривается как ответвление, '
 'участком магистрали он не считается, поэтому участков магистрали восемь – от камеры до камеры.'),
 ('Далее трасса идёт на юг вдоль восточной части района, пересекает границу МР-4 и приходит в камеру К7, поставленную в '
  'южной части МР-4 под общественным центром; от неё отходят трубы к ИТП И10 и И11. За камерой К7 магистраль продолжается '
  'до самого удалённого абонента – ИТП И12, которым она и заканчивается (как на рисунке 1.1 методических указаний [1]). '
  'Таким образом, главная магистраль состоит из восьми участков: семь участков от ТЭЦ до камеры К7 и восьмой – от К7 до И12.'))
# ---------- table 2
t=T[1]
setc(t.rows[7].cells[3],'350')
setc(t.rows[8].cells[1],'К7–И12'); setc(t.rows[8].cells[2],'1 ИТП'); setc(t.rows[8].cells[3],'75')
setc(t.rows[9].cells[3],f(sum(L),0))
# ---------- 4.1 text
r=P[171].runs
r[0].text=("Расходы по участкам магистрали находятся начиная с её конца – от ИТП И12 – и далее по направлению к ТЭЦ; при таком "
 "порядке ни один ИТП не выпадает из расчёта. Последний участок К7 – И12 питает один ИТП, значит, через него проходит G'")
r[5].text=("). Каждый следующий участок, ближе к источнику, несёт расход предыдущего и добавку G'")
para(184,'до концевой камеры К8','до наиболее удалённого абонента – ИТП И12')
# ---------- table 5
t=T[4]
names=['ТЭЦ–К1','К1–К2','К2–К3','К3–К4','К4–К5','К5–К6','К6–К7','К7–И12']
for j,rw in enumerate(rows,start=1):
    v=[names[j-1],f(rw['l'],0),f(rw['G']),f(rw['H0']),f(rw['Rl'],1),f(rw['dpre']*1000,0),f"{rw['d']*1000:.0f} ({rw['Dy']})",
       f(rw['w']),f(rw['Re']/1e6),f(rw['R'],1),str(rw['n']),f(rw['xi']),f(rw['le'],1),f(rw['dp'],0),f(rw['dH']),f(rw['H1'])]
    for k,s in enumerate(v,start=1): setc(t.rows[k].cells[j],s)
# ---------- 4.2 conclusion paragraph 201
r=P[201].runs
r[0].text='В конце главной магистрали, на вводе наиболее удалённого абонента – ИТП И12, располагаемый напор H'
r[2].text=(f' = {f(Hk[8])} м. Для последнего участка К7 – И12 (G = {f(rows[7]["G"])} кг/с) расчётный диаметр '
 f'{f(rows[7]["dpre"]*1000,0)} мм; при ближайшем по сортаменту внутреннем диаметре 82 мм напор у И12 опустился бы ниже 20 м, '
 f'а при 125 мм оказался бы выше 25 м, поэтому принят диаметр 100 мм. Требование H')
r[4].text=(f' ≥ 20 м соблюдено, напор находится в рекомендуемом интервале 20–25 м. Скорость воды на участках магистрали – '
 f'от {f(min(x["w"] for x in rows))} до {f(max(x["w"] for x in rows))} м/с, на всех участках режим квадратичный.')
# ---------- table 6
t=T[5]
delrow(t,13)
for i,b in enumerate(B,start=1):
    v=[b['nm'],str(b['l']),f(b['G']),f"{b['d']*1000:.0f} ({b['Dy']})",f(b['w']),f(b['R'],1),f(b['dH']),f(b['Hk']),f(b['Hu'])]
    for k,s in enumerate(v): setc(t.rows[i].cells[k],s)
# ---------- table 7
t=T[6]; delrow(t,10)
x=[0]
for l in L: x.append(x[-1]+l)
Hp=[125]; Ho=[25]
for rw in rows: Hp.append(Hp[-1]-rw['dH']); Ho.append(Ho[-1]+rw['dH'])
for i,nm in enumerate(['ТЭЦ','К1','К2','К3','К4','К5','К6','К7','И12']):
    for k,s in enumerate([nm,f(x[i],0),f(Hp[i]),f(Ho[i]),f(Hp[i]-Ho[i])]): setc(t.rows[i+1].cells[k],s)
# ---------- table 8
t=T[7]; delrow(t,21)
for i,row in enumerate(T8,start=1):
    nm,D,l,qn,ql,v=row
    for k,s in enumerate([nm,str(D),f(l,0),f(q[D][0],1),f(q[D][1],1),f(qn,1),f(ql),f(v)]): setc(t.rows[i].cells[k],s)
setc(t.rows[21].cells[2],f(SL,0)); setc(t.rows[21].cells[6],f(S)); setc(t.rows[21].cells[7],f(V,1))
# ---------- table 9
lo=loss(S,V); lold=loss(481.90,550.1); kk=lo['Q']/lold['Q']
t=T[8]
num=lambda s: float(s.replace(',','.').replace('–','-'))
for row in t.rows[1:]:
    c=[x.text for x in row.cells]
    t1,t2,Gt=num(c[1]),num(c[2]),num(c[3])
    QS,Qp,Qo=[num(c[j])*kk for j in (4,5,6)]
    dt1=Qp/(Gt/3.6*4.19); dt2=Qo/(Gt/3.6*4.19)
    o1=num(c[5])/(Gt/3.6*4.19); o2=num(c[6])/(Gt/3.6*4.19)
    new=[f(QS,1),f(Qp,1),f(Qo,1),f(dt1),f(dt2),f(num(c[9])+dt1-o1,1),f(num(c[10])-(dt2-o2),1)]
    old=[c[j] for j in range(4,11)]
    if old[3:]!=[f(num(c[5])/(Gt/3.6*4.19)),f(num(c[6])/(Gt/3.6*4.19)),f(t1+num(c[5])/(Gt/3.6*4.19),1),f(t2-num(c[6])/(Gt/3.6*4.19),1)]: print('T9 check',c)
    for j,s in zip(range(4,11),new): setc(row.cells[j],s)
    if old!=new: print('T9',c[0],old,'->',new)
# ---------- table 10
t=T[9]
def t10(label,val):
    for row in t.rows:
        if row.cells[0].text.startswith(label): print('T10',label,row.cells[2].text,'->',val); setc(row.cells[2],val); return
    raise KeyError(label)
Bt=round(7621.1928/(1-round(lo['qp'],4))); Bk=round(44*1926*3600/1e6/(1-round(lo['qp'],4)))
t10('Напор у последнего абонента',f(Hk[8]))
t10('Годовые потери теплоты в сетях',f(lo['P'],0))
t10('Доля потерь от отпуска ТЭЦ',f(lo['qp']*100))
t10('Годовой расход топлива ТЭЦ',f'{f(Bt,0)} / {f(Bk,0)}')
# ---------- appendix
para(265,'Сторона квартала 249 м на листе равна 49,8 мм. Сначала вычерчиваются кварталы сетки 3 × 2,',
     'Сторона района 557 м – 111,4 мм, ОЦ 249 м – 49,8 мм. Сначала вычерчиваются граница района, ОЦ и микрорайоны,')
t=T[10]
rowsA={r.cells[0].text:r for r in t.rows}
yK7=107+115/5; yI12=107+40/5
setc(rowsA['К7'].cells[2],f(yK7,1))
setc(rowsA['И10'].cells[1],f(153.0-10.8,1)); setc(rowsA['И10'].cells[2],f(yK7,1))
setc(rowsA['И11'].cells[2],f(yK7,1))
setc(rowsA['И12'].cells[2],f(yI12,1))
i8=[i for i,r in enumerate(t.rows) if r.cells[0].text=='К8'][0]; delrow(t,i8)
d.save('out/stage1.docx')
print('Hk',[round(h,2) for h in Hk],'lo',lo['P'],lo['qp'],Bt,Bk)
