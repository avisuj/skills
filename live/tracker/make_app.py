"""Turn the health-tracker template into a module that reads its data from window.__T."""
import re, sys
src = open(sys.argv[1], encoding='utf-8').read()
a = src.index('/* ===== TRACKER_DATA_START ===== */'); b = src.index('/* ===== TRACKER_DATA_END ===== */') + len('/* ===== TRACKER_DATA_END ===== */')
names = ['DATA_VERSION','GOALS','ROUTINE','RULES','MONTHLY','YOY_SUMMER','OURA_MONTHLY','WEEKS','LIVING_PLAN','HEADER']
src = src[:a] + 'const { ' + ', '.join(names) + ' } = window.__T;' + src[b:]
i = src.index('const OW = '); j = src.index(';\n', i)
src = src[:i] + 'const OW = window.__T.OW' + src[j:]
open(sys.argv[2], 'w', encoding='utf-8').write(src)
