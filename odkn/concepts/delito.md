---
type: Concept
title: Taxonomía de Delitos, Grupos Penales y Violencia
description: Vocabulario unificado de tipos penales y categorías delictivas del OBSCD con mapeo de variantes ortográficas.
tags:
- delitos
- codigo-penal
- taxonomia
- TLP:CLEAR
status: stable
generated:
  by: obscd-etl/0.4
  at: '2026-12-12T18:23:11Z'
x-odkn:
  labels:
    pref_label:
      es: Taxonomía de Delitos OBSCD
      en: OBSCD Crime Taxonomy
    alt_label:
      es:
      - Delitos de Alta Connotación Social
      - Tipos Penales Bolivia
  relations:
  - predicate: skos:closeMatch
    ref: wd:Q83267
  - predicate: skos:broader
    path: /concepts/seguridad_ciudadana.md
  - predicate: skos:related
    path: /classifications/dim_delitos.md
---

# Taxonomía de Delitos, Grupos Penales y Violencia

## Criterio de Normalización

Se unificaron diferencias de normalización Unicode (NFD vs NFC), mayúsculas/minúsculas (`Robo Agravado` vs `Robo agravado`, `Trata de Personas` vs `Trata de personas`) y sufijos de notas al pie (`Feminicidio(1)`, `Infanticidio(2)`, `Violencia Física(2)`).

Véase el clasificador tabular en [dim_delitos](../classifications/dim_delitos.md) y la variable [categoria_concepto_id](../variables/categoria_concepto_id.md).

## Catálogo Completo (103 conceptos)

| delito_concepto_id | tipo_taxonomia | nombre_canonico | cuadros | obs | variantes_crudas |
| :--- | :--- | :--- | ---: | ---: | :--- |
| DELITO:ABIGEATO | delito | Abigeato | 9 | 63 | Abigeato |
| DELITO:ABUSO_SEXUAL | delito | Abuso sexual | 11 | 77 | Abuso Sexual |
| DELITO:ACOSO_SEXUAL | delito | Acoso sexual | 11 | 77 | Acoso Sexual |
| DELITO:ASESINATO | delito | Asesinato | 11 | 77 | Asesinato |
| DELITO:CORRUPCION_DE_NINA_NINO_O_ADOLESCENTE | delito | Corrupción de Niña, Niño o Adolescente | 11 | 77 | Corrupción de Niña, Niño o Adolescente |
| DELITO:ESTUPRO | delito | Estupro | 11 | 77 | Estupro |
| DELITO:FEMINICIDIO | delito | Feminicidio | 11 | 77 | Feminicidio \| Feminicidio(1) |
| DELITO:HOMICIDIO | delito | Homicidio | 11 | 77 | Homicidio |
| DELITO:HURTO | delito | Hurto | 9 | 63 | Hurto |
| DELITO:INFANTICIDIO | delito | Infanticidio | 11 | 77 | Infanticidio \| Infanticidio(2) |
| DELITO:LESIONES_GRAVES_Y_LEVES | delito | Lesiones graves y leves | 11 | 77 | Lesiones Graves y Leves \| Lesiones graves y leves |
| DELITO:LESIONES_GRAVISIMAS | delito | Lesiones gravísimas | 11 | 77 | Lesiones gravísimas |
| DELITO:PARRICIDIO | delito | Parricidio | 9 | 63 | Parricidio |
| DELITO:PORNOGRAFIA | delito | Pornografía | 11 | 77 | Pornografía |
| DELITO:PRIVACION_DE_LIBERTAD | delito | Privación de libertad | 11 | 77 | Privación de libertad \| Privación de libertad |
| DELITO:PROXENETISMO | delito | Proxenetismo | 11 | 77 | Proxenetismo |
| DELITO:RAPTO | delito | Rapto | 11 | 77 | Rapto |
| DELITO:ROBO | delito | Robo | 9 | 63 | Robo |
| DELITO:ROBO_AGRAVADO | delito | Robo agravado | 9 | 63 | Robo Agravado \| Robo agravado |
| DELITO:SECUESTRO | delito | Secuestro | 11 | 77 | Secuestro |
| DELITO:SUBSTRACCION_DE_UN_MENOR_O_INCAPAZ | delito | Substracción de un menor o incapaz | 11 | 77 | Substracción de un menor o incapaz |
| DELITO:TENENCIA_PORTE_O_PORTACION_Y_USO_DE_ARMAS_NO_CONVENCIONALES | delito | Tenencia, porte o portación y uso de armas no convencionales | 10 | 70 | Tenencia, Porte o Portación y Uso de Armas no Convencionales \| Tenencia, porte o portación y uso de armas no convencionales |
| DELITO:TENENCIA_Y_PORTE_O_PORTACION_ILICITA | delito | Tenencia y porte o portación ilícita | 10 | 70 | Tenencia y Porte o Portación Ilicita \| Tenencia y porte o portación ilicita |
| DELITO:TRAFICO_DE_PERSONAS | delito | Tráfico de personas | 11 | 77 | Tráfico de personas |
| DELITO:TRAFICO_ILICITO_DE_ARMAS | delito | Tráfico ilícito de armas | 9 | 63 | Tráfico ilícito de armas |
| DELITO:TRATA_DE_PERSONAS | delito | Trata de personas | 11 | 77 | Trata de Personas \| Trata de personas |
| DELITO:VIOLACION | delito | Violación | 11 | 77 | Violación |
| DELITO:VIOLACION_DE_INFANTE_NINA_NINO_O_ADOLESCENTE | delito | Violación de infante, niña, niño o adolescente | 11 | 77 | Violación de Infante, Niña, Niño o Adolescente |
| DELITO:VIOLENCIA_SEXUAL_COMERCIAL | delito | Violencia sexual comercial | 10 | 70 | Violencia Sexual Comercial \| Violencia sexual comercial |
| GRUPO_DELITO:ABANDONO_DE_NINOS_O_DE_OTRAS_PERSONAS_INCAPACES | grupo_delitos | Abandono de niños o de otras personas incapaces | 1 | 7 | Abandono de niños o de otras personas incapaces |
| GRUPO_DELITO:ABORTO | grupo_delitos | Aborto | 1 | 7 | Aborto |
| GRUPO_DELITO:ACTOS_SEXUALES_ABUSIVOS | grupo_delitos | Actos Sexuales Abusivos | 1 | 7 | Actos Sexuales Abusivos |
| GRUPO_DELITO:APROPIACION_INDEBIDA | grupo_delitos | Apropiación indebida | 1 | 7 | Apropiación indebida |
| GRUPO_DELITO:CHEQUE_SIN_PROVISION_DE_FONDOS | grupo_delitos | Cheque sin provisión de fondos | 1 | 7 | Cheque sin provisión de fondos |
| GRUPO_DELITO:CORRUPCION_ENRIQUECIMIENTO_ILICITO_E_INVESTIGACION_DE_FORTUNAS | grupo_delitos | Corrupción, enriquecimiento ilícito e investigación de fortunas | 1 | 7 | Corrupción, enriquecimiento ilícito e investigación de fortunas |
| GRUPO_DELITO:DANOS | grupo_delitos | Daños | 1 | 7 | Daños |
| GRUPO_DELITO:DELITOS_COMETIDOS_POR_FUNCIONARIOS_PUBLICOS | grupo_delitos | Delitos cometidos por funcionarios públicos | 1 | 7 | Delitos cometidos por funcionarios públicos |
| GRUPO_DELITO:DELITOS_COMETIDOS_POR_PARTICULARES | grupo_delitos | Delitos cometidos por particulares | 1 | 7 | Delitos cometidos por particulares |
| GRUPO_DELITO:DELITOS_CONTRA_EL_DERECHO_DE_AUTOR | grupo_delitos | Delitos contra el derecho de autor | 1 | 7 | Delitos contra el derecho de autor |
| GRUPO_DELITO:DELITOS_CONTRA_EL_DERECHO_INTERNACIONAL | grupo_delitos | Delitos contra el Derecho Internacional | 1 | 7 | Delitos contra el Derecho Internacional |
| GRUPO_DELITO:DELITOS_CONTRA_EL_HONOR | grupo_delitos | Delitos contra el honor | 1 | 7 | Delitos contra el honor |
| GRUPO_DELITO:DELITOS_CONTRA_EL_MATRIMONIO_Y_EL_ESTADO_CIVIL | grupo_delitos | Delitos contra el matrimonio y el estado civil | 1 | 7 | Delitos contra el matrimonio y el estado civil |
| GRUPO_DELITO:DELITOS_CONTRA_LAS_PERSONAS | grupo_delitos | Delitos contra las personas | 4 | 28 | Delitos contra las personas |
| GRUPO_DELITO:DELITOS_CONTRA_LA_ACTIVIDAD_JUDICIAL | grupo_delitos | Delitos contra la actividad judicial | 1 | 7 | Delitos contra la actividad judicial |
| GRUPO_DELITO:DELITOS_CONTRA_LA_AUTORIDAD_DE_LAS_DECISIONES_JUDICIALES | grupo_delitos | Delitos contra la autoridad de las decisiones judiciales | 1 | 7 | Delitos contra la autoridad de las decisiones judiciales |
| GRUPO_DELITO:DELITOS_CONTRA_LA_DIGNIDAD_DEL_SER_HUMANO | grupo_delitos | Delitos contra la dignidad del ser humano | 1 | 7 | Delitos contra la dignidad del ser humano |
| GRUPO_DELITO:DELITOS_CONTRA_LA_ECONOMIA_NACIONAL | grupo_delitos | Delitos contra la economía nacional | 1 | 7 | Delitos contra la economía nacional |
| GRUPO_DELITO:DELITOS_CONTRA_LA_ECONOMIA_NACIONAL_LA_INDUSTRIA_Y_EL_COMERCIO | grupo_delitos | Delitos contra la economía nacional, la industria y el comercio | 1 | 7 | Delitos contra la economía nacional, la industria y el comercio |
| GRUPO_DELITO:DELITOS_CONTRA_LA_FAMILIA | grupo_delitos | Delitos contra la familia | 1 | 7 | Delitos contra la familia |
| GRUPO_DELITO:DELITOS_CONTRA_LA_FE_PUBLICA | grupo_delitos | Delitos contra la fe pública | 1 | 7 | Delitos contra la fe pública |
| GRUPO_DELITO:DELITOS_CONTRA_LA_FUNCION_JUDICIAL | grupo_delitos | Delitos contra la función judicial | 1 | 7 | Delitos contra la Función judicial |
| GRUPO_DELITO:DELITOS_CONTRA_LA_FUNCION_PUBLICA | grupo_delitos | Delitos contra la función pública | 1 | 7 | Delitos contra la Función Pública |
| GRUPO_DELITO:DELITOS_CONTRA_LA_INDUSTRIA_Y_EL_COMERCIO | grupo_delitos | Delitos contra la industria y el comercio | 1 | 7 | Delitos contra la industria y el comercio |
| GRUPO_DELITO:DELITOS_CONTRA_LA_INTEGRIDAD_CORPORAL_Y_LA_DIGNIDAD_DEL_SER_HUMANO | grupo_delitos | Delitos contra la integridad corporal y la dignidad del ser humano | 1 | 7 | Delitos contra la integridad corporal y la dignidad del ser humano |
| GRUPO_DELITO:DELITOS_CONTRA_LA_INTEGRIDAD_CORPORAL_Y_LA_SALUD | grupo_delitos | Delitos contra la integridad corporal y la salud | 1 | 7 | Delitos contra la integridad corporal y la salud |
| GRUPO_DELITO:DELITOS_CONTRA_LA_INVIOLABILIDAD_DEL_DOMICILIO | grupo_delitos | Delitos contra la inviolabilidad del domicilio | 1 | 7 | Delitos contra la inviolabilidad del domicilio |
| GRUPO_DELITO:DELITOS_CONTRA_LA_INVIOLABILIDAD_DEL_SECRETO | grupo_delitos | Delitos contra la inviolabilidad del secreto | 1 | 7 | Delitos contra la inviolabilidad del secreto |
| GRUPO_DELITO:DELITOS_CONTRA_LA_LIBERTAD | grupo_delitos | Delitos contra la libertad | 4 | 28 | Delitos contra la libertad |
| GRUPO_DELITO:DELITOS_CONTRA_LA_LIBERTAD_DE_TRABAJO | grupo_delitos | Delitos contra la libertad de trabajo | 1 | 7 | Delitos contra la libertad de trabajo |
| GRUPO_DELITO:DELITOS_CONTRA_LA_LIBERTAD_INDIVIDUAL | grupo_delitos | Delitos contra la libertad individual | 1 | 7 | Delitos contra la libertad individual |
| GRUPO_DELITO:DELITOS_CONTRA_LA_LIBERTAD_SEXUAL | grupo_delitos | Delitos contra la libertad sexual | 4 | 28 | Delitos contra la libertad sexual |
| GRUPO_DELITO:DELITOS_CONTRA_LA_PROPIEDAD | grupo_delitos | Delitos contra la propiedad | 4 | 28 | Delitos contra la propiedad(1) |
| GRUPO_DELITO:DELITOS_CONTRA_LA_SALUD_PUBLICA | grupo_delitos | Delitos contra la salud pública | 1 | 7 | Delitos contra la salud pública |
| GRUPO_DELITO:DELITOS_CONTRA_LA_SEGURIDAD_COMUN | grupo_delitos | Delitos contra la seguridad común | 1 | 7 | Delitos contra la seguridad común |
| GRUPO_DELITO:DELITOS_CONTRA_LA_SEGURIDAD_DEL_ESTADO | grupo_delitos | Delitos contra la seguridad del Estado | 1 | 7 | Delitos contra la Seguridad del Estado |
| GRUPO_DELITO:DELITOS_CONTRA_LA_SEGURIDAD_DE_LOS_MEDIOS_DE_TRANSPORTE_Y_COMUNICACION | grupo_delitos | Delitos contra la seguridad de los medios de transporte y comunicación | 1 | 7 | Delitos contra la seguridad de los medios de transporte y comunicación |
| GRUPO_DELITO:DELITOS_CONTRA_LA_SEGURIDAD_EXTERIOR_DEL_ESTADO | grupo_delitos | Delitos contra la Seguridad Exterior del Estado | 1 | 7 | Delitos contra la Seguridad Exterior del Estado |
| GRUPO_DELITO:DELITOS_CONTRA_LA_SEGURIDAD_INTERIOR_DEL_ESTADO | grupo_delitos | Delitos contra la Seguridad Interior del Estado | 1 | 7 | Delitos contra la Seguridad Interior del Estado |
| GRUPO_DELITO:DELITOS_CONTRA_LA_TRANQUILIDAD_PUBLICA | grupo_delitos | Delitos contra la Tranquilidad Pública | 1 | 7 | Delitos contra la Tranquilidad Pública |
| GRUPO_DELITO:DELITOS_CONTRA_LA_VIDA | grupo_delitos | Delitos contra la vida | 4 | 28 | Delitos contra la vida |
| GRUPO_DELITO:DELITOS_CONTRA_LOS_DEBERES_DE_ASISTENCIA_FAMILIAR | grupo_delitos | Delitos contra los deberes de asistencia familiar | 1 | 7 | Delitos contra los deberes de asistencia familiar |
| GRUPO_DELITO:DELITOS_DE_ARMAS_DE_FUEGO | grupo_delitos | Delitos de armas de fuego | 4 | 28 | Delitos de armas de fuego |
| GRUPO_DELITO:DELITOS_ELECTORALES | grupo_delitos | Delitos electorales | 1 | 7 | Delitos electorales |
| GRUPO_DELITO:DELITOS_FINANCIEROS | grupo_delitos | Delitos financieros | 1 | 7 | Delitos financieros |
| GRUPO_DELITO:DELITOS_INFORMATICOS | grupo_delitos | Delitos informáticos | 1 | 7 | Delitos informáticos |
| GRUPO_DELITO:DELITOS_TRIBUTARIOS | grupo_delitos | Delitos tributarios | 1 | 7 | Delitos tributarios |
| GRUPO_DELITO:DELITO_DE_AVASALLAMIENTO | grupo_delitos | Delito de avasallamiento | 4 | 28 | Delito de avasallamiento |
| GRUPO_DELITO:ESTAFA | grupo_delitos | Estafa | 1 | 7 | Estafa |
| GRUPO_DELITO:EXTORSION | grupo_delitos | Extorsión | 1 | 7 | Extorsión |
| GRUPO_DELITO:FALSIFICACION_DE_DOCUMENTOS_EN_GENERAL | grupo_delitos | Falsificación de documentos en general | 1 | 7 | Falsificación de documentos en general |
| GRUPO_DELITO:FALSIFICACION_DE_MONEDA_BILLETES_DE_BANCO_TITULOS_AL_PORTADOR_Y_DOCUMENTOS_DE_CREDITO | grupo_delitos | Falsificación de moneda, billetes de banco, títulos al portador y documentos de crédito | 1 | 7 | Falsificación de moneda, billetes de banco, títulos al portador y documentos de crédito |
| GRUPO_DELITO:FALSIFICACION_DE_SELLOS_PAPEL_SELLADO_TIMBRES_MARCAS_Y_CONTRASENAS | grupo_delitos | Falsificación de sellos, papel sellado, timbres, marcas y contraseñas | 1 | 7 | Falsificación de sellos, papel sellado, timbres, marcas y contraseñas |
| GRUPO_DELITO:HOMICIDIO_NO_INTENCIONAL | grupo_delitos | Homicidio no intencional | 1 | 7 | Homicidio no intencional |
| GRUPO_DELITO:INCENDIOS_Y_OTROS_ESTRAGOS | grupo_delitos | Incendios y otros estragos | 1 | 7 | Incendios y otros estragos |
| GRUPO_DELITO:INTEGRIDAD_SEXUAL_DE_NINAS_NINOS_Y_ADOLESCENTES_EN_ENTORNOS_DIGITALES | grupo_delitos | Integridad sexual de niñas, niños y adolescentes en entornos digitales | 1 | 7 | Integridad sexual de niñas, niños y adolescentes en entornos digitales |
| GRUPO_DELITO:OTRAS_DEFRAUDACIONES | grupo_delitos | Otras defraudaciones | 1 | 7 | Otras defraudaciones |
| GRUPO_DELITO:OTROS_ACTOS_DE_HURTO_Y_ROBO | grupo_delitos | Otros actos de hurto y robo | 1 | 7 | Otros actos de hurto y robo |
| GRUPO_DELITO:OTROS_DELITOS_CONTRA_LA_LIBERTAD | grupo_delitos | Otros delitos contra la libertad | 1 | 7 | Otros Delitos contra la libertad |
| GRUPO_DELITO:OTROS_DELITOS_CONTRA_LA_LIBERTAD_SEXUAL | grupo_delitos | Otros delitos contra la libertad sexual | 1 | 7 | Otros delitos contra la libertad sexual |
| GRUPO_DELITO:OTROS_DELITOS_CONTRA_LA_PROPIEDAD | grupo_delitos | Otros delitos contra la propiedad | 1 | 7 | Otros delitos contra la propiedad |
| GRUPO_DELITO:OTROS_DELITOS_CONTRA_LA_VIDA | grupo_delitos | Otros delitos contra la vida | 1 | 7 | Otros delitos contra la vida |
| GRUPO_DELITO:OTROS_DELITOS_DE_CONTROL_DE_ARMAS_DE_FUEGO_MUNICIONES_EXPLOSIVOS_Y_OTROS_RELACIONADOS | grupo_delitos | Otros delitos de control de armas de fuego, municiones, explosivos y otros relacionados | 1 | 7 | Otros delitos de control de armas de fuego, municiones, explosivos y otros relacionados |
| GRUPO_DELITO:OTROS_DELITOS_RELACIONADOS | grupo_delitos | Otros delitos relacionados | 1 | 7 | Otros delitos relacionados |
| GRUPO_DELITO:REGIMEN_PENAL_Y_ADMINISTRATIVO_DE_LA_LEGITIMACION_DE_GANANCIAS_ILICITAS | grupo_delitos | Régimen penal y administrativo de la legitimacion de ganancias ilícitas | 1 | 7 | Régimen penal y administrativo de la legitimacion de ganancias ilícitas |
| GRUPO_DELITO:TRATA_DE_PERSONAS_DELITOS_CONEXOS_Y_TRAFICO_DE_PERSONAS | grupo_delitos | Trata de personas, delitos conexos y tráfico de personas | 4 | 28 | Trata de personas, delitos conexos y tráfico de personas |
| GRUPO_DELITO:TRATOS_CRUELES_Y_BIOCIDIO | grupo_delitos | Tratos crueles y biocidio | 1 | 7 | Tratos crueles y biocidio |
| GRUPO_DELITO:ULTRAJES_AL_PUDOR_PUBLICO | grupo_delitos | Ultrajes al pudor público | 1 | 7 | Ultrajes al pudor público |
| GRUPO_DELITO:USURA | grupo_delitos | Usura | 1 | 7 | Usura |
| GRUPO_DELITO:USURPACION | grupo_delitos | Usurpación | 1 | 7 | Usurpación |
| GRUPO_DELITO:VIOLENCIA_FAMILIAR | grupo_delitos | Violencia familiar | 4 | 28 | Violencia Familiar \| Violencia familiar |
| VIOL:FISICA | tipo_violencia | Violencia Física | 10 | 70 | Violencia Física(2) |
| VIOL:OTROS | tipo_violencia | Otros | 10 | 70 | Otros(3) |
| VIOL:PSICOLOGICA | tipo_violencia | Violencia Psicológica | 10 | 70 | Violencia Psicológica |
