"""Monta o projeto QGIS com as camadas do trabalho já estilizadas, em SIRGAS 2000 (EPSG:4674).
Precisa do Python do QGIS (PyQGIS). Caminhos relativos: o projeto abre em qualquer máquina
desde que a pasta do trabalho seja copiada inteira.
Entrada: 02_processed_data/municipios_lisa.gpkg · Saída: 04_outputs/celeiro_do_mundo.qgz"""
import os
from qgis.core import (QgsApplication, QgsProject, QgsVectorLayer, QgsCoordinateReferenceSystem,
                       QgsCategorizedSymbolRenderer, QgsRendererCategory, QgsFillSymbol,
                       QgsGraduatedSymbolRenderer, QgsClassificationQuantile, QgsGradientColorRamp)
from qgis.PyQt.QtGui import QColor

R = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
GPKG = os.path.join(R, "02_processed_data", "municipios_lisa.gpkg")
SAIDA = os.path.join(R, "04_outputs", "celeiro_do_mundo.qgz")

qgs = QgsApplication([], False); qgs.initQgis()
proj = QgsProject.instance()
proj.setCrs(QgsCoordinateReferenceSystem("EPSG:4674"))
proj.setFilePathStorage(proj.filePathStorage().__class__.Relative)  # caminhos relativos


def camada(nome):
    lyr = QgsVectorLayer(f"{GPKG}|layername=lisa", nome, "ogr")
    assert lyr.isValid(), GPKG
    return lyr


def preenchimento(cor, borda="#ffffff", largura="0.05"):
    return QgsFillSymbol.createSimple({"color": cor, "outline_color": borda, "outline_width": largura})


def graduada(nome, campo, c1, c2):
    lyr = camada(nome)
    r = QgsGraduatedSymbolRenderer(campo)
    r.setClassificationMethod(QgsClassificationQuantile())
    r.setSourceSymbol(preenchimento("#cccccc"))
    r.setSourceColorRamp(QgsGradientColorRamp(QColor(c1), QColor(c2)))
    r.updateClasses(lyr, 5)
    lyr.setRenderer(r)
    lyr.setSubsetString(f'"{campo}" IS NOT NULL')
    return lyr


# 1) indicadores de base (desligados por padrão)
com = graduada("% commodities no valor da produção", "pct_commodity", "#f7fcb9", "#005a32")
ivu = graduada("Índice de vulnerabilidade (Censo 2022)", "ivul", "#fee8c8", "#7f0000")

# 2) LISA bivariado com as mesmas cores do mapa_03
lisa = camada("LISA bivariado: commodities × vulnerabilidade")
cores = {"Alto-Alto": "#d7191c", "Baixo-Baixo": "#2c7bb6", "Alto-Baixo": "#fdae61",
         "Baixo-Alto": "#abd9e9", "Não significativo": "#eeeeee"}
cont = {}
for f in lisa.getFeatures():
    cont[f["lisa"]] = cont.get(f["lisa"], 0) + 1
cats = [QgsRendererCategory(k, preenchimento(v, "#bbbbbb"), f"{k} ({cont.get(k, 0)})") for k, v in cores.items()]
lisa.setRenderer(QgsCategorizedSymbolRenderer("lisa", cats))

for lyr in (com, ivu, lisa):
    proj.addMapLayer(lyr)
raiz = proj.layerTreeRoot()
for lyr in (com, ivu):
    raiz.findLayer(lyr.id()).setItemVisibilityChecked(False)

proj.setTitle("Celeiro do mundo, prato vazio")
proj.write(SAIDA)
print("projeto salvo:", SAIDA, "| camadas:", [l.name() for l in proj.mapLayers().values()], "| LISA:", cont)
qgs.exitQgis()
