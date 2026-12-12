---
type: Concept
title: Taxonomía Territorial (Ámbitos, Departamentos, Municipios y Países)
description: Estándar territorial cruzable con ISO 3166-2:BO, códigos departamentales INE y códigos ISO 3166-1 alpha-3.
tags:
- territorio
- iso-3166
- bolivia
- municipios
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
x-odkn:
  labels:
    pref_label:
      es: Taxonomía Territorial OBSCD
      en: OBSCD Territorial Taxonomy
    alt_label:
      es:
      - ISO 3166-2:BO
      - Códigos INE Bolivia
      - Municipios Bolivia
  relations:
  - predicate: dct:spatial
    ref: wd:Q750
  - predicate: skos:closeMatch
    ref: wd:Q12585
  - predicate: skos:broader
    path: /concepts/seguridad_ciudadana.md
  - predicate: skos:related
    path: /classifications/dim_territorios.md
---

# Taxonomía Territorial

## Reglas de Armonización para Cruces

1. **Unificación de Municipios y Capitales:** Las dimensiones crudas `Municipio` y `Municipios capitales de departamento y El Alto` convergen en `dimension_id = 'municipio'`. Las 9 capitales departamentales y El Alto reciben el prefijo ISO de su departamento incluso cuando el cuadro es nacional (`ambito = BOLIVIA`), permitiendo cruzar `2.1.3` con `9.2.7.1.1` mediante `categoria_concepto_id = 'BO-S:SANTA_CRUZ_DE_LA_SIERRA'`.
2. **Desambiguación de Homónimos:** `Entre Ríos` existe en Cochabamba (`BO-C:ENTRE_RIOS`) y en Tarija (`BO-T:ENTRE_RIOS`); ambos quedan separados mediante el prefijo departamental.
3. **Corrección Tipográfica y Notas:** Se limpian marcadores (`Bolivia*` -> `Bolivia`, `Peru` -> `Perú`, `Santa Lucia` -> `Santa Lucía`, `Puerto Suarez` -> `Puerto Suárez`).

Véase el clasificador tabular en [dim_territorios](../classifications/dim_territorios.md) y las variables [ambito_id](../variables/ambito_id.md) y [categoria_concepto_id](../variables/categoria_concepto_id.md).

## Países, Regiones y Departamentos (41 entradas)

| territorio_id | nombre_canonico | codigo_estandar | concepto_uri |
| :--- | :--- | :--- | :--- |
| BO-B | Beni | BO-B | http://www.wikidata.org/entity/Q233169 |
| BO-C | Cochabamba | BO-C | http://www.wikidata.org/entity/Q233917 |
| BO-H | Chuquisaca | BO-H | http://www.wikidata.org/entity/Q235110 |
| BO-L | La Paz | BO-L | http://www.wikidata.org/entity/Q272784 |
| BO-N | Pando | BO-N | http://www.wikidata.org/entity/Q235362 |
| BO-O | Oruro | BO-O | http://www.wikidata.org/entity/Q1061368 |
| BO-P | Potosí | BO-P | http://www.wikidata.org/entity/Q238079 |
| BO-S | Santa Cruz | BO-S | http://www.wikidata.org/entity/Q235106 |
| BO-T | Tarija | BO-T | http://www.wikidata.org/entity/Q233933 |
| BO | Bolivia | BO | http://www.wikidata.org/entity/Q750 |
| PAIS:ARG | Argentina | ARG | http://www.wikidata.org/entity/Q414 |
| PAIS:ATG | Antigua y Barbuda | ATG | http://www.wikidata.org/entity/Q781 |
| PAIS:BHS | Bahamas | BHS | http://www.wikidata.org/entity/Q778 |
| PAIS:BOL | Bolivia | BOL | http://www.wikidata.org/entity/Q750 |
| PAIS:BRA | Brasil | BRA | http://www.wikidata.org/entity/Q155 |
| PAIS:BRB | Barbados | BRB | http://www.wikidata.org/entity/Q244 |
| PAIS:CHL | Chile | CHL | http://www.wikidata.org/entity/Q298 |
| PAIS:COL | Colombia | COL | http://www.wikidata.org/entity/Q739 |
| PAIS:CRI | Costa Rica | CRI | http://www.wikidata.org/entity/Q800 |
| PAIS:DMA | Dominica | DMA | http://www.wikidata.org/entity/Q784 |
| PAIS:DOM | República Dominicana | DOM | http://www.wikidata.org/entity/Q786 |
| PAIS:ECU | Ecuador | ECU | http://www.wikidata.org/entity/Q736 |
| PAIS:GTM | Guatemala | GTM | http://www.wikidata.org/entity/Q774 |
| PAIS:GUY | Guyana | GUY | http://www.wikidata.org/entity/Q734 |
| PAIS:HND | Honduras | HND | http://www.wikidata.org/entity/Q783 |
| PAIS:HTI | Haití | HTI | http://www.wikidata.org/entity/Q790 |
| PAIS:JAM | Jamaica | JAM | http://www.wikidata.org/entity/Q766 |
| PAIS:KNA | San Cristóbal y Nieves | KNA | http://www.wikidata.org/entity/Q763 |
| PAIS:LCA | Santa Lucía | LCA | http://www.wikidata.org/entity/Q760 |
| PAIS:MEX | México | MEX | http://www.wikidata.org/entity/Q96 |
| PAIS:PAN | Panamá | PAN | http://www.wikidata.org/entity/Q804 |
| PAIS:PER | Perú | PER | http://www.wikidata.org/entity/Q419 |
| PAIS:PRI | Puerto Rico | PRI | http://www.wikidata.org/entity/Q1183 |
| PAIS:PRY | Paraguay | PRY | http://www.wikidata.org/entity/Q733 |
| PAIS:SLV | El Salvador | SLV | http://www.wikidata.org/entity/Q792 |
| PAIS:SUR | Surinam | SUR | http://www.wikidata.org/entity/Q730 |
| PAIS:TCA | Islas Turcas y Caicos | TCA | http://www.wikidata.org/entity/Q18221 |
| PAIS:TTO | Trinidad y Tobago | TTO | http://www.wikidata.org/entity/Q754 |
| PAIS:URY | Uruguay | URY | http://www.wikidata.org/entity/Q77 |
| PAIS:VCT | San Vicente y Las Granadinas | VCT | http://www.wikidata.org/entity/Q757 |
| ALC | America Latina Y El Caribe | ALC | http://www.wikidata.org/entity/Q12585 |

## Municipios (114 entradas únicas por departamento)

| territorio_id | nombre_canonico | departamento_iso | concepto_uri |
| :--- | :--- | :--- | :--- |
| BO-B:GUAYARAMERIN | Guayaramerín | BO-B | https://datosbolivia.org/concept/obscd/municipio/bo-b/guayaramerin |
| BO-B:RESTO_DE_MUNICIPIOS | Resto de municipios | BO-B | https://datosbolivia.org/concept/obscd/municipio/bo-b/resto_de_municipios |
| BO-B:RIBERALTA | Riberalta | BO-B | https://datosbolivia.org/concept/obscd/municipio/bo-b/riberalta |
| BO-B:RURRENABAQUE | Rurrenabaque | BO-B | https://datosbolivia.org/concept/obscd/municipio/bo-b/rurrenabaque |
| BO-B:SAN_BORJA | San Borja | BO-B | https://datosbolivia.org/concept/obscd/municipio/bo-b/san_borja |
| BO-B:SAN_JAVIER | San Javier | BO-B | https://datosbolivia.org/concept/obscd/municipio/bo-b/san_javier |
| BO-B:SAN_RAMON | San Ramón | BO-B | https://datosbolivia.org/concept/obscd/municipio/bo-b/san_ramon |
| BO-B:TRINIDAD | Trinidad | BO-B | http://www.wikidata.org/entity/Q33524 |
| BO-C:ARBIETO | Arbieto | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/arbieto |
| BO-C:CHIMORE | Chimoré | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/chimore |
| BO-C:CLIZA | Cliza | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/cliza |
| BO-C:COCHABAMBA | Cochabamba | BO-C | http://www.wikidata.org/entity/Q183124 |
| BO-C:COLCAPIRHUA | Colcapirhua | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/colcapirhua |
| BO-C:ENTRE_RIOS | Entre Ríos | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/entre_rios |
| BO-C:PUERTO_VILLARROEL | Puerto Villarroel | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/puerto_villarroel |
| BO-C:PUNATA | Punata | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/punata |
| BO-C:QUILLACOLLO | Quillacollo | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/quillacollo |
| BO-C:RESTO_DE_MUNICIPIOS | Resto de municipios | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/resto_de_municipios |
| BO-C:SACABA | Sacaba | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/sacaba |
| BO-C:SIPE_SIPE | Sipe Sipe | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/sipe_sipe |
| BO-C:TARATA | Tarata | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/tarata |
| BO-C:TIQUIPAYA | Tiquipaya | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/tiquipaya |
| BO-C:VILLA_TUNARI | Villa Tunari | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/villa_tunari |
| BO-C:VINTO | Vinto | BO-C | https://datosbolivia.org/concept/obscd/municipio/bo-c/vinto |
| BO-H:CAMARGO | Camargo | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/camargo |
| BO-H:CULPINA | Culpina | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/culpina |
| BO-H:INCAHUASI | Incahuasi | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/incahuasi |
| BO-H:MACHARETI | Macharetí | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/machareti |
| BO-H:MONTEAGUDO | Monteagudo | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/monteagudo |
| BO-H:PADILLA | Padilla | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/padilla |
| BO-H:RESTO_DE_MUNICIPIOS | Resto de municipios | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/resto_de_municipios |
| BO-H:SAN_LUCAS | San Lucas | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/san_lucas |
| BO-H:SUCRE | Sucre | BO-H | http://www.wikidata.org/entity/Q2907 |
| BO-H:TARVITA | Tarvita | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/tarvita |
| BO-H:VILLA_CHARCAS | Villa Charcas | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/villa_charcas |
| BO-H:VILLA_SERRANO | Villa Serrano | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/villa_serrano |
| BO-H:YAMPARAEZ | Yamparáez | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/yamparaez |
| BO-H:YOTALA | Yotala | BO-H | https://datosbolivia.org/concept/obscd/municipio/bo-h/yotala |
| BO-L:ACHACACHI | Achacachi | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/achacachi |
| BO-L:CALAMARCA | Calamarca | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/calamarca |
| BO-L:CARANAVI | Caranavi | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/caranavi |
| BO-L:CHULUMANI | Chulumani | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/chulumani |
| BO-L:COPACABANA | Copacabana | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/copacabana |
| BO-L:CORIPATA | Coripata | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/coripata |
| BO-L:COROICO | Coroico | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/coroico |
| BO-L:EL_ALTO | El Alto | BO-L | http://www.wikidata.org/entity/Q182491 |
| BO-L:LAJA | Laja | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/laja |
| BO-L:LA_ASUNTA | La Asunta | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/la_asunta |
| BO-L:LA_PAZ | La Paz | BO-L | http://www.wikidata.org/entity/Q1491 |
| BO-L:PALOS_BLANCOS | Palos Blancos | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/palos_blancos |
| BO-L:PATACAMAYA | Patacamaya | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/patacamaya |
| BO-L:RESTO_DE_MUNICIPIOS | Resto de municipios | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/resto_de_municipios |
| BO-L:SICA_SICA | Sica Sica | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/sica_sica |
| BO-L:SORATA | Sorata | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/sorata |
| BO-L:VIACHA | Viacha | BO-L | https://datosbolivia.org/concept/obscd/municipio/bo-l/viacha |
| BO-N:BOLPEBRA | Bolpebra | BO-N | https://datosbolivia.org/concept/obscd/municipio/bo-n/bolpebra |
| BO-N:COBIJA | Cobija | BO-N | http://www.wikidata.org/entity/Q271190 |
| BO-N:FILADELFIA | Filadelfia | BO-N | https://datosbolivia.org/concept/obscd/municipio/bo-n/filadelfia |
| BO-N:NUEVA_ESPERANZA | Nueva Esperanza | BO-N | https://datosbolivia.org/concept/obscd/municipio/bo-n/nueva_esperanza |
| BO-N:PORVENIR | Porvenir | BO-N | https://datosbolivia.org/concept/obscd/municipio/bo-n/porvenir |
| BO-N:PUERTO_GONZALES_MORENO | Puerto Gonzalo Moreno | BO-N | https://datosbolivia.org/concept/obscd/municipio/bo-n/puerto_gonzales_moreno |
| BO-N:PUERTO_RICO | Puerto Rico | BO-N | https://datosbolivia.org/concept/obscd/municipio/bo-n/puerto_rico |
| BO-N:RESTO_DE_MUNICIPIOS | Resto de municipios | BO-N | https://datosbolivia.org/concept/obscd/municipio/bo-n/resto_de_municipios |
| BO-O:CARACOLLO | Caracollo | BO-O | https://datosbolivia.org/concept/obscd/municipio/bo-o/caracollo |
| BO-O:CHALLAPATA | Challapata | BO-O | https://datosbolivia.org/concept/obscd/municipio/bo-o/challapata |
| BO-O:COIPASA | Coipasa | BO-O | https://datosbolivia.org/concept/obscd/municipio/bo-o/coipasa |
| BO-O:CORQUE | Corque | BO-O | https://datosbolivia.org/concept/obscd/municipio/bo-o/corque |
| BO-O:HUANUNI | Huanuni | BO-O | https://datosbolivia.org/concept/obscd/municipio/bo-o/huanuni |
| BO-O:HUAYLLAMARCA | Huayllamarca | BO-O | https://datosbolivia.org/concept/obscd/municipio/bo-o/huayllamarca |
| BO-O:ORURO | Oruro | BO-O | http://www.wikidata.org/entity/Q214552 |
| BO-O:POOPO | Poopó | BO-O | https://datosbolivia.org/concept/obscd/municipio/bo-o/poopo |
| BO-O:RESTO_DE_MUNICIPIOS | Resto de municipios | BO-O | https://datosbolivia.org/concept/obscd/municipio/bo-o/resto_de_municipios |
| BO-O:SABAYA | Sabaya | BO-O | https://datosbolivia.org/concept/obscd/municipio/bo-o/sabaya |
| BO-O:SALINAS_DE_GARCIA_MENDOZA | Salinas de García Mendoza | BO-O | https://datosbolivia.org/concept/obscd/municipio/bo-o/salinas_de_garcia_mendoza |
| BO-O:TOLEDO | Toledo | BO-O | https://datosbolivia.org/concept/obscd/municipio/bo-o/toledo |
| BO-P:BETANZOS | Betanzos | BO-P | https://datosbolivia.org/concept/obscd/municipio/bo-p/betanzos |
| BO-P:CHAYANTA | Chayanta | BO-P | https://datosbolivia.org/concept/obscd/municipio/bo-p/chayanta |
| BO-P:LLALLAGUA | Llallagua | BO-P | https://datosbolivia.org/concept/obscd/municipio/bo-p/llallagua |
| BO-P:POTOSI | Potosí | BO-P | http://www.wikidata.org/entity/Q35045 |
| BO-P:PUNA | Puna | BO-P | https://datosbolivia.org/concept/obscd/municipio/bo-p/puna |
| BO-P:RESTO_DE_MUNICIPIOS | Resto de municipios | BO-P | https://datosbolivia.org/concept/obscd/municipio/bo-p/resto_de_municipios |
| BO-P:TUPIZA | Tupiza | BO-P | https://datosbolivia.org/concept/obscd/municipio/bo-p/tupiza |
| BO-P:UNCIA | Uncía | BO-P | https://datosbolivia.org/concept/obscd/municipio/bo-p/uncia |
| BO-P:UYUNI | Uyuni | BO-P | https://datosbolivia.org/concept/obscd/municipio/bo-p/uyuni |
| BO-P:VILLAZON | Villazón | BO-P | https://datosbolivia.org/concept/obscd/municipio/bo-p/villazon |
| BO-S:ASCENSION_DE_GUARAYOS | Ascensión de Guarayos | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/ascension_de_guarayos |
| BO-S:CAMIRI | Camiri | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/camiri |
| BO-S:COTOCA | Cotoca | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/cotoca |
| BO-S:EL_TORNO | El Torno | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/el_torno |
| BO-S:LA_GUARDIA | La Guardia | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/la_guardia |
| BO-S:MINEROS | Mineros | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/mineros |
| BO-S:MONTERO | Montero | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/montero |
| BO-S:PAILON | Pailón | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/pailon |
| BO-S:PORONGO | Porongo | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/porongo |
| BO-S:PORTACHUELO | Portachuelo | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/portachuelo |
| BO-S:PUERTO_QUIJARRO | Puerto Quijarro | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/puerto_quijarro |
| BO-S:PUERTO_SUAREZ | Puerto Suárez | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/puerto_suarez |
| BO-S:RESTO_DE_MUNICIPIOS | Resto de municipios | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/resto_de_municipios |
| BO-S:SANTA_CRUZ_DE_LA_SIERRA | Santa Cruz de la Sierra | BO-S | http://www.wikidata.org/entity/Q170688 |
| BO-S:SAN_IGNACIO_DE_VELASCO | San Ignacio de Velasco | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/san_ignacio_de_velasco |
| BO-S:SAN_JOSE_DE_CHIQUITOS | San José de Chiquitos | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/san_jose_de_chiquitos |
| BO-S:SAN_JULIAN | San Julián | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/san_julian |
| BO-S:WARNES | Warnes | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/warnes |
| BO-S:YAPACANI | Yapacaní | BO-S | https://datosbolivia.org/concept/obscd/municipio/bo-s/yapacani |
| BO-T:BERMEJO | Bermejo | BO-T | https://datosbolivia.org/concept/obscd/municipio/bo-t/bermejo |
| BO-T:CARAPARI | Caraparí | BO-T | https://datosbolivia.org/concept/obscd/municipio/bo-t/carapari |
| BO-T:ENTRE_RIOS | Entre Ríos | BO-T | https://datosbolivia.org/concept/obscd/municipio/bo-t/entre_rios |
| BO-T:PADCAYA | Padcaya | BO-T | https://datosbolivia.org/concept/obscd/municipio/bo-t/padcaya |
| BO-T:RESTO_DE_MUNICIPIOS | Resto de municipios | BO-T | https://datosbolivia.org/concept/obscd/municipio/bo-t/resto_de_municipios |
| BO-T:TARIJA | Tarija | BO-T | http://www.wikidata.org/entity/Q38511 |
| BO-T:URIONDO | Uriondo | BO-T | https://datosbolivia.org/concept/obscd/municipio/bo-t/uriondo |
| BO-T:VILLAMONTES | Villamontes | BO-T | https://datosbolivia.org/concept/obscd/municipio/bo-t/villamontes |
| BO-T:VILLA_SAN_LORENZO | Villa San Lorenzo | BO-T | https://datosbolivia.org/concept/obscd/municipio/bo-t/villa_san_lorenzo |
| BO-T:YACUIBA | Yacuiba | BO-T | https://datosbolivia.org/concept/obscd/municipio/bo-t/yacuiba |
