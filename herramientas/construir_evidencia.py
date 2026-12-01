import json
from pathlib import Path
SALIDA = Path(__file__).resolve().parent.parent / "vista" / "datos" / "evidencia.json"
T = {  # temas del observatorio + uno nuevo
 "poblacion_territorio":"Población y territorio","identidad_derechos_civiles":"Identidad y derechos civiles",
 "educacion_formacion":"Educación y formación","inclusion_digital":"Inclusión digital",
 "estudio_trabajo_desempleo":"Estudio, trabajo y desempleo","calidad_empleo_ingresos":"Calidad del empleo e ingresos",
 "autonomia_economica_vivienda":"Autonomía económica y vivienda","salud_nutricion_bienestar":"Salud, nutrición y bienestar",
 "sexualidad_reproduccion_familia":"Sexualidad, reproducción y familia","seguridad_discriminacion_violencia":"Seguridad, discriminación y violencia",
 "participacion_ciudadania":"Participación y ciudadanía"}
NIV = {"A":"Datos oficiales o encuesta representativa","B":"Encuesta amplia no representativa","C":"Estudio cualitativo o exploratorio","D":"Síntesis o documento de política"}
E = []
def add(**k): E.append(k)
add(id="fes-2024",titulo="Explorando contrastes: la democracia en ojos de la juventud boliviana",institucion="Friedrich-Ebert-Stiftung (FES)",tipo_inst="Fundación",anio=2024,
 tipo="Encuesta en línea",nivel="B",muestra="1.103 jóvenes de 15 a 35 años, panel web",territorio=["Nacional"],
 temas=["participacion_ciudadania","estudio_trabajo_desempleo"],
 resumen="Informe Bolivia de la encuesta regional «Juventudes: asignatura pendiente», aplicada en 14 países sobre actitudes políticas, participación y visión del país.",
 hallazgos=["Tres de cada cinco jóvenes se ubican en el centro ideológico; uno de cada cinco a la izquierda y uno a la derecha.","El 52% está insatisfecho con el funcionamiento de la democracia.","El 48% de los mayores de 18 años encuestados busca empleo.","Bajo interés en la política y poca confianza en las instituciones, pero confianza en el voto como herramienta de cambio."],
 indicadores=["I042"],url="https://bolivia.fes.de/actividades/default-dc420aef53e93affe9343870aa223571.html",ingreso="2026-11-02")
add(id="kas-aru-2025",titulo="Percepción democrática en jóvenes (tercera edición)",institucion="Konrad-Adenauer-Stiftung (KAS) y Fundación Aru",tipo_inst="Fundación",anio=2025,
 tipo="Encuesta",nivel="B",muestra="Jóvenes de cinco ciudades",territorio=["La Paz","El Alto","Cochabamba","Santa Cruz","Tarija"],
 temas=["participacion_ciudadania"],
 resumen="Encuesta urbana sobre representación, confianza en la política y satisfacción con la democracia antes de las elecciones generales de 2025.",
 hallazgos=["El 43% no se siente representado por ningún líder o candidato.","El 41% siente desconfianza hacia la política.","El 83% está poco o nada satisfecho con la democracia.","El 71% votaría aunque el voto no fuera obligatorio."],
 indicadores=[],url="https://www.kas.de/es/web/bolivien/einzeltitel/-/content/percepcion-democratica-en-jovenes",ingreso="2026-11-04")
add(id="contratexto-2025",titulo="Análisis cualitativo del consumo informativo y las actitudes políticas de jóvenes en el sur de Bolivia",institucion="Durán, Sandoval, Hernández, Veliz y Alarcón · revista Contratexto",tipo_inst="Academia",anio=2025,
 tipo="Cualitativo",nivel="C",muestra="56 estudiantes de 16 y 17 años, 7 unidades educativas, 14 entrevistas grupales",territorio=["Sucre"],
 temas=["participacion_ciudadania","inclusion_digital"],
 resumen="Explora cómo se informan los bachilleres de Sucre y qué piensan de la democracia, con un juego de cartas adaptado y entrevistas grupales.",
 hallazgos=["El consumo informativo es incidental y ocurre sobre todo en redes sociales, aunque reconocen su baja credibilidad.","Desconfían de los gobernantes pero apoyan la democracia electoral.","Se sienten invisibilizados por autoridades y medios; piden acceso equitativo al trabajo.","Hay diferencias entre colegios privados y fiscales en sus posturas sobre pluralismo."],
 indicadores=["I031"],url="https://doi.org/10.26439/contratexto2025.n43.7437",ingreso="2026-11-06")
add(id="cedla-2024",titulo="Alerta Laboral: empleo juvenil en Bolivia",institucion="CEDLA",tipo_inst="Centro de investigación",anio=2024,
 tipo="Análisis de datos oficiales",nivel="A",muestra="Encuesta de Hogares 2021 (INE), jóvenes de 14 a 29 años",territorio=["Nacional"],
 temas=["calidad_empleo_ingresos","estudio_trabajo_desempleo"],
 resumen="Boletín del Día del Trabajo que sistematiza la situación laboral de la juventud con datos oficiales.",
 hallazgos=["El 75% de los jóvenes ocupados está en el sector informal.","El 47% gana hasta un salario mínimo y solo el 12% aporta al sistema de pensiones.","El 53% de los desempleados de 19 a 29 años tiene educación superior.","El 56% de los jóvenes trabajadores tiene más formación de la que exige su puesto."],
 indicadores=["I067","I064","I042","I062"],url="https://correodelsur.com/economia/20240502_cinco-de-cada-10-jovenes-trabaja-pero-en-condiciones-precarias.html",ingreso="2026-10-28")
add(id="cedla-2021",titulo="«Busco y no encuentro»: el desempleo juvenil en Bolivia",institucion="CEDLA · Bruno Rojas Callejas",tipo_inst="Centro de investigación",anio=2021,
 tipo="Análisis de datos oficiales",nivel="A",muestra="Encuestas de Hogares 2014-2019, jóvenes de 15 a 24 años",territorio=["Nacional"],
 temas=["calidad_empleo_ingresos","estudio_trabajo_desempleo"],
 resumen="Boletín de seguimiento a políticas públicas sobre desempleo y precariedad laboral juvenil en un periodo de desaceleración.",
 hallazgos=["El 98,4% del empleo urbano juvenil era precario en 2019.","El 71% del empleo juvenil urbano era de precariedad extrema, en aumento respecto a años previos."],
 indicadores=["I042","I062","I066"],url="https://biblioteca-repositorio.clacso.edu.ar/bitstream/CLACSO/16789/1/cc_38.pdf",ingreso="2026-10-20")
add(id="cepb-2024",titulo="Diagnóstico y análisis para la detección de necesidades de los jóvenes y propuestas de mejora del mercado laboral",institucion="CEPB e INFOCAL Santa Cruz · Beatriz Muriel",tipo_inst="Sector privado",anio=2024,
 tipo="Mixto",nivel="A",muestra="Encuestas de Hogares 2014-2020, encuestas empresariales CEPB y 2 talleres con 23 jóvenes",territorio=["Santa Cruz","Oruro","Potosí","Tarija","Sucre","Trinidad","Cobija"],
 temas=["estudio_trabajo_desempleo","calidad_empleo_ingresos"],
 resumen="Diagnóstico del mercado laboral juvenil urbano (16 a 28 años) con propuestas desde el sector empresarial.",
 hallazgos=["Participan en el mercado laboral 63 de cada 100 hombres jóvenes y 42 de cada 100 mujeres.","Solo el 22,5% de los jóvenes ocupados está en la economía formal.","El 65,8% trabaja en microempresas de 1 a 4 personas.","El ingreso mensual de los hombres jóvenes supera en 35% al de las mujeres."],
 indicadores=["I040","I067","I074"],url="https://cepb.org.bo/wp-content/uploads/2024/10/1.-Diagnostico-y-Analisis-para-la-Deteccion-de-Necesidades-de-los-Jovenes.pdf",ingreso="2026-10-30")
add(id="ipdrs-2025",titulo="Juventud rural urbana: empleabilidad en la Amazonía, el Chaco y la Chiquitanía",institucion="IPDRS (consorcio We Effect, IPDRS y APCOB)",tipo_inst="ONG",anio=2025,
 tipo="Exploratorio",nivel="C",muestra="148 jóvenes de 16 a 29 años y entrevistas a centros de formación y empleadores",territorio=["Sena","San Lorenzo","Macharetí","Huacaya","Concepción","Lomerío"],
 temas=["estudio_trabajo_desempleo","educacion_formacion"],
 resumen="Estudio exploratorio sobre la brecha entre formación y oportunidades laborales para jóvenes de tierras bajas.",
 hallazgos=["Más del 73% de quienes estudiaron y trabajan lo hacen fuera de su área de formación.","La falta de demanda laboral local es la principal barrera percibida.","El plan de negocios es la formación más pedida, sobre todo por mujeres."],
 indicadores=["I017","I043"],url="https://ipdrs.org/wp-content/uploads/2025/01/IPDRS-Analisis-de-las-necesidades-de-Capacitacion-y-Oportunidades-Laborales-para-Jovenes-CH-CH-AM-2025.pdf",ingreso="2026-11-10")
add(id="voces-valientes-2024",titulo="Voces valientes: impacto de las violencias en la salud mental de niñez y adolescencia",institucion="Educo, SEPAMOS y UCB (IICC)",tipo_inst="ONG",anio=2024,
 tipo="Mixto",nivel="B",muestra="583 estudiantes de 10 a 19 años en 20 unidades educativas, más 31 entrevistas",territorio=["La Paz"],
 temas=["seguridad_discriminacion_violencia","salud_nutricion_bienestar"],
 resumen="Estudio con co-investigadores adolescentes sobre violencia escolar y familiar y su relación con la salud mental.",
 hallazgos=["El 64% de los estudiantes de secundaria vivió violencia psicológica en el último año.","El 78,4% de los de secundaria percibe bullying en su unidad educativa.","Los indicadores de ansiedad aparecen en cerca de la mitad de los estudiantes.","La exposición a entornos violentos multiplica por cuatro la probabilidad de indicadores de depresión."],
 indicadores=["I110","I112","I146"],url="https://www.iicc.ucb.edu.bo/wp-content/uploads/2025/03/Reporte-Voces-Valientes.pdf",ingreso="2026-11-12")
add(id="rostros-violencia-2026",titulo="Los rostros de la violencia en Bolivia",institucion="Save the Children, UCB (IICC) y alianza Joining Forces",tipo_inst="ONG",anio=2026,
 tipo="Mixto",nivel="B",muestra="Estudiantes de unidades educativas; incluye niñez y adolescencia con discapacidad",territorio=["La Paz"],
 temas=["seguridad_discriminacion_violencia","salud_nutricion_bienestar"],
 resumen="Estudio cuantitativo y cualitativo sobre violencia escolar, acoso en línea y sus efectos en el bienestar.",
 hallazgos=["El 62% identifica la escuela como principal lugar de violencia psicológica.","El 43% de estudiantes con discapacidad percibe haber sufrido bullying.","El 20,45% percibe agresiones o acoso por internet.","El bullying y el ciberbullying duplican la probabilidad de síntomas psicosomáticos."],
 indicadores=["I146"],url="https://eju.tv/?p=5009628",ingreso="2026-11-20")
add(id="ureport-2022",titulo="Sondeo U-Report sobre salud mental de adolescentes y jóvenes",institucion="UNICEF Bolivia",tipo_inst="Organismo internacional",anio=2022,
 tipo="Sondeo en línea",nivel="B",muestra="Adolescentes y jóvenes registrados en U-Report (sondeo referencial)",territorio=["Nacional"],
 temas=["salud_nutricion_bienestar"],
 resumen="Sondeo de opinión sobre el impacto de la pandemia en la salud emocional y las relaciones familiares.",
 hallazgos=["Ocho de cada diez dicen sentir angustia, depresión o ansiedad, pero no buscan apoyo psicológico.","El 61% señala que la pandemia deterioró las relaciones familiares.","El 83% se declara agobiado por el estudio y el rendimiento escolar."],
 indicadores=["I110","I112","I113"],url="https://www.unicef.org/bolivia/comunicados-prensa/ocho-de-cada-10-adolescentes-pasan-angustia-depresi%C3%B3n-y-ansiedad-pero-no-buscan",ingreso="2026-10-15")
add(id="familia-segura-2024",titulo="Familia Segura: atención de ideación e intento suicida",institucion="UNICEF Bolivia",tipo_inst="Organismo internacional",anio=2024,
 tipo="Registro administrativo",nivel="D",muestra="Casos atendidos por la línea gratuita desde 2020",territorio=["Nacional"],
 temas=["salud_nutricion_bienestar"],
 resumen="Balance del servicio gratuito de apoyo psicoemocional en el Día de la Salud Mental.",
 hallazgos=["La línea atendió 1.423 casos de ideación suicida y 293 de intento desde 2020.","El suicidio es la cuarta causa de muerte entre adolescentes de 15 a 19 años."],
 indicadores=["I114"],url="https://www.unicef.org/bolivia/comunicados-prensa/familia-segura-de-unicef-salv%C3%B3-del-suicidio-343-ni%C3%B1as-ni%C3%B1os-y-adolescentes",ingreso="2026-10-16")
add(id="sitan-2026",titulo="Análisis de situación de los derechos de la niñez y la adolescencia en Bolivia (2015-2025)",institucion="UDAPE y UNICEF Bolivia",tipo_inst="Estado",anio=2026,
 tipo="Análisis de datos oficiales",nivel="A",muestra="Censo 2024, Encuesta de Hogares, EDSA y registros administrativos",territorio=["Nacional"],
 temas=["educacion_formacion","seguridad_discriminacion_violencia","sexualidad_reproduccion_familia","salud_nutricion_bienestar"],
 resumen="Diagnóstico de diez años con enfoque interseccional por género, pertenencia étnica, área, pobreza y discapacidad.",
 hallazgos=["La conclusión de secundaria (19 a 21 años) subió de 63% a 78% entre 2015 y 2025.","La brecha en conclusión de secundaria entre los grupos más y menos favorecidos llega a 57 puntos.","El 16,1% de jóvenes indígenas de 15 a 24 años reportó discriminación, frente a 11,6% de no indígenas."],
 indicadores=["I016","I135"],url="https://www.unicef.org/bolivia/media/6931/file/An%C3%A1lisis%20de%20situaci%C3%B3n%20de%20los%20derechos%20de%20la%20ni%C3%B1ez%20y%20la%20adolescencia%20en%20Bolivia%20(2015%E2%80%932025).pdf.pdf",ingreso="2026-11-18")
add(id="onu-guia-2025",titulo="Guía especializada del Sistema de las Naciones Unidas en Bolivia sobre el enfoque de juventudes",institucion="Grupo Interagencial de Juventudes, ONU Bolivia",tipo_inst="Organismo internacional",anio=2025,
 tipo="Síntesis",nivel="D",muestra="Revisión de fuentes oficiales y programas",territorio=["Nacional"],
 temas=["poblacion_territorio","participacion_ciudadania","calidad_empleo_ingresos","sexualidad_reproduccion_familia"],
 resumen="Marco conceptual, normativo y programático para incorporar el enfoque de juventudes en políticas públicas.",
 hallazgos=["Las personas de 18 a 28 años son cerca del 30% de la población según el Censo 2024.","La informalidad y el subempleo afectan a más del 60% de los jóvenes que trabajan.","En las elecciones de 2014 solo 32 jóvenes obtuvieron un escaño, la mayoría como suplentes."],
 indicadores=["I002"],url="https://bolivia.un.org/sites/default/files/2025-09/GUIA%20DE%20JUVENTUDES%202025%20V.2_compressed_0.pdf",ingreso="2026-10-22")
add(id="milena-2022",titulo="Consecuencias socioeconómicas del embarazo en la adolescencia en Bolivia (MILENA)",institucion="Ministerio de Salud y UNFPA",tipo_inst="Estado",anio=2022,
 tipo="Análisis de datos oficiales",nivel="A",muestra="Modelo de costos con datos nacionales",territorio=["Nacional"],
 temas=["sexualidad_reproduccion_familia","educacion_formacion"],
 resumen="Estima el costo para las mujeres y el país del abandono y rezago educativo asociado a la maternidad temprana.",
 hallazgos=["El abandono y rezago educativo por embarazo adolescente cuesta unos 153,7 millones de dólares al año.","La maternidad temprana reduce los ingresos y el proyecto de vida de las madres jóvenes."],
 indicadores=["I128","I131"],url="https://eju.tv/?p=3686033",ingreso="2026-10-12")
add(id="valores-2018",titulo="Los valores sociales de la juventud en Bolivia",institucion="Ciudadanía, UNFPA y UNICEF",tipo_inst="Centro de investigación",anio=2018,
 tipo="Encuesta representativa",nivel="A",muestra="Población adolescente, Encuesta Mundial de Valores",territorio=["Nacional"],
 temas=["participacion_ciudadania","seguridad_discriminacion_violencia"],
 resumen="Informe nacional de la Encuesta Mundial de Valores aplicada a adolescentes: confianza, seguridad, trabajo y convivencia.",
 hallazgos=["Aborda seguridad, violencia y resolución de conflictos.","Analiza la ética del trabajo y su relación con la economía."],
 indicadores=[],url="https://www.unicef.org/bolivia/informes/los-valores-sociales-de-la-juventud-en-bolivia",ingreso="2026-10-05")
add(id="conectando-2025",titulo="Conectando Bolivia: encuesta nacional sobre mujeres, tecnología y violencia digital",institucion="AGETIC y ONU Mujeres, con InternetBolivia.org y Aguayo",tipo_inst="Estado",anio=2025,
 tipo="Encuesta nacional",nivel="A",muestra="Mujeres y niñas; trabajo de campo de IPSOS Ciesmori",territorio=["Nacional"],
 temas=["inclusion_digital","seguridad_discriminacion_violencia"],
 resumen="Primera encuesta nacional sobre acceso, uso y violencia de género facilitada por la tecnología.",
 hallazgos=["El 27% de las mujeres encuestadas vivió abuso sexual vinculado a la tecnología.","El 31% sufrió violaciones de privacidad por mal uso de sus datos.","Las brechas de acceso afectan sobre todo a mujeres jóvenes, rurales e indígenas."],
 indicadores=["I031","I033","I030"],url="https://www.agetic.gob.bo/wp-content/uploads/2025/04/Informe-de-Resultados-Encuesta-Nacional-firmado.pdf",ingreso="2026-11-08")
add(id="onumujeres-2021",titulo="Aproximaciones a la violencia de género en internet durante la pandemia en Bolivia",institucion="ONU Mujeres · coordinación Eliana Quiroz",tipo_inst="Organismo internacional",anio=2021,
 tipo="Mixto",nivel="C",muestra="Cuatro ciudades, enero 2020 a septiembre 2021",territorio=["La Paz","Cochabamba","Santa Cruz","Tarija"],
 temas=["inclusion_digital","seguridad_discriminacion_violencia"],
 resumen="Línea de base sobre violencia digital de género y revisión del marco normativo.",
 hallazgos=["Los registros administrativos no tienen variables específicas de violencia digital.","Propone una línea de base cuantitativa a partir de encuesta y perfiles por ciudad."],
 indicadores=[],url="https://lac.unwomen.org/sites/default/files/2023-04/Aproximaciones-de-la-Violencia-de-Genero-en-Internet-Estudio-2021%20Bolivia.pdf",ingreso="2026-10-08")
add(id="lgbti-2023",titulo="Primera encuesta virtual a la población LGBTI de Bolivia",institucion="Defensoría del Pueblo e INE",tipo_inst="Estado",anio=2023,
 tipo="Encuesta en línea",nivel="B",muestra="4.054 participantes de los 9 departamentos",territorio=["Nacional"],
 temas=["seguridad_discriminacion_violencia","calidad_empleo_ingresos","salud_nutricion_bienestar"],
 resumen="Encuesta sobre discriminación y acceso a salud, empleo y vivienda de personas LGBTI. No publica cifras específicas para jóvenes.",
 hallazgos=["El 53% sufrió discriminación en el último año, pero solo el 4% la denunció.","Solo el 25% tiene empleo formal con seguridad social.","El 65% no sabe cómo acceder al Sistema Único de Salud."],
 indicadores=["I135","I137"],url="https://agenciapresentes.org/en/2024/12/02/bolivia-primera-encuesta-virtual-devela-gran-exclusion-de-personas-lgbti",ingreso="2026-11-14")
add(id="horn-2024",titulo="La multilocalidad y los desafíos identitarios de jóvenes indígenas en Bolivia",institucion="Horn, Casagrande, Illanes, Revilla, Serrano y Torrico · revista Miríada",tipo_inst="Academia",anio=2024,
 tipo="Investigación-acción participativa",nivel="C",muestra="Cuatro grupos de jóvenes indígenas co-investigadores, 2021-2023",territorio=["Chuquisaca","El Alto","Beni","Santa Cruz"],
 temas=["poblacion_territorio","identidad_derechos_civiles","participacion_ciudadania"],
 resumen="Analiza cómo los jóvenes indígenas viven entre la comunidad y la ciudad, y cómo sostienen su identidad y su lucha territorial.",
 hallazgos=["La movilidad no es una migración de ida: los jóvenes circulan entre campo y ciudad por falta de servicios y trabajo.","La ciudad funciona como espacio de formación y defensa territorial.","Las mujeres jóvenes disputan jerarquías patriarcales y de edad en sus organizaciones."],
 indicadores=["I011","I006"],url="https://eprints.whiterose.ac.uk/id/eprint/209598/",ingreso="2026-11-03")
add(id="tiraque-2024",titulo="Juventud rural y futuros posibles en Tiraque (Cochabamba)",institucion="Nelson Antequera · UCB Cochabamba, revista Consciencias Sociales",tipo_inst="Academia",anio=2024,
 tipo="Mixto",nivel="B",muestra="381 estudiantes de 16 a 18 años y grupos focales",territorio=["Tiraque"],
 temas=["educacion_formacion","poblacion_territorio","inclusion_digital"],
 resumen="Estudia las expectativas educativas, laborales y migratorias de los bachilleres de un municipio rural.",
 hallazgos=["Más del 90% realiza algún trabajo, sobre todo agrícola familiar.","Solo el 7% quiere quedarse en Tiraque; el 46% quiere migrar y el 47% quizá lo haga.","El municipio no tiene educación superior y egresan más de 300 bachilleres al año."],
 indicadores=["I019","I011"],url="https://con-sciencias.ucb.edu.bo/a/article/download/154/218/240",ingreso="2026-11-05")
add(id="sucre-migracion-2025",titulo="Factores que atraen e impulsan la migración interna en jóvenes del municipio de Sucre",institucion="Cuellar y Campos · USFX, revista UCV-Scientia",tipo_inst="Academia",anio=2025,
 tipo="Encuesta",nivel="B",muestra="383 personas de 18 a 35 años, muestreo probabilístico",territorio=["Sucre"],
 temas=["poblacion_territorio","calidad_empleo_ingresos"],
 resumen="Mide motivos e intención de migrar de jóvenes y adultos jóvenes de Sucre.",
 hallazgos=["El 74,7% manifestó intención de migrar, sobre todo por oportunidades laborales.","El 40,7% ya migró temporalmente, principalmente a Santa Cruz y Potosí.","La relación estadística entre factores e intención es débil; faltan variables como redes familiares."],
 indicadores=["I011"],url="https://revistas.ucv.edu.pe/index.php/ucv-scientia/article/download/3895/2574/7534",ingreso="2026-11-07")
add(id="desercion-scz-2026",titulo="Deserción universitaria en Bolivia: análisis de factores socioeconómicos, personales y académicos",institucion="Sánchez, Poquechoque y Torres · UTEPSA, revista Pulso",tipo_inst="Academia",anio=2026,
 tipo="Encuesta",nivel="C",muestra="Estudiantes de una universidad privada",territorio=["Santa Cruz de la Sierra"],
 temas=["educacion_formacion"],
 resumen="Analiza los factores que llevan al abandono en una universidad privada cruceña, con énfasis en la orientación vocacional.",
 hallazgos=["Identifica factores socioeconómicos, personales y académicos asociados al abandono.","Señala la falta de orientación vocacional como factor a atender."],
 indicadores=["I019","I020"],url="https://doi.org/10.58265/pulso.8818",ingreso="2026-11-24")
add(id="umsa-drogas-2024",titulo="Factores relacionados con el consumo de alcohol, tabaco y otras drogas en estudiantes de medicina de La Paz",institucion="Universidad Mayor de San Andrés (repositorio)",tipo_inst="Academia",anio=2024,
 tipo="Encuesta",nivel="B",muestra="869 universitarios de universidades privadas",territorio=["La Paz"],
 temas=["salud_nutricion_bienestar"],
 resumen="Estudio descriptivo y analítico sobre prevalencia y factores del consumo en estudiantes de medicina.",
 hallazgos=["El consumo de alcohol, tabaco y marihuana es mayor en hombres.","El consumo se concentra entre los 22 y 24 años.","El consumo de amigos y familiares se asocia al consumo propio."],
 indicadores=["I115","I118"],url="https://repositorio.umsa.bo/xmlui/handle/123456789/40249",ingreso="2026-10-25")
add(id="dsdr-2021",titulo="Derechos sexuales y derechos reproductivos en la congeladora: efectos de la pandemia en adolescentes y jóvenes",institucion="Alianza por la Solidaridad",tipo_inst="ONG",anio=2021,
 tipo="Mixto",nivel="C",muestra="Adolescentes y jóvenes de 8 municipios",territorio=["Nacional"],
 temas=["sexualidad_reproduccion_familia","seguridad_discriminacion_violencia"],
 resumen="Documenta barreras de acceso a anticoncepción, prevención y servicios de salud sexual durante la pandemia.",
 hallazgos=["Las barreras previas de acceso a prevención de embarazos e ITS se agravaron con la pandemia.","Registra violencias de género hacia adolescentes y jóvenes durante la cuarentena."],
 indicadores=["I126","I125"],url="https://med.unc.edu/oghe/wp-content/uploads/sites/613/2022/09/DSDR-en-la-congeladora_Efectos-de-la-pandemia-por-Covid19_compressed.pdf",ingreso="2026-10-10")
add(id="noviazgo-2019",titulo="Violencia en el noviazgo en estudiantes universitarios: un problema de todos",institucion="Universidad Católica Boliviana (IICC)",tipo_inst="Academia",anio=2019,
 tipo="Encuesta",nivel="B",muestra="Estudiantes universitarios",territorio=["La Paz"],
 temas=["seguridad_discriminacion_violencia","sexualidad_reproduccion_familia"],
 resumen="Libro que reúne investigaciones sobre violencia en el enamoramiento y propone programas de prevención.",
 hallazgos=["Propone programas de prevención basados en la teoría de la acción razonada."],
 indicadores=["I143","I144"],url="https://iicc.ucb.edu.bo/wp-content/uploads/2020/02/LIBRO-VIOLENCIA-EN-EL-NOVIAZGO.pdf",ingreso="2026-10-03")
add(id="internetbolivia-2023",titulo="Voces locales y diálogos interculturales: derechos digitales de jóvenes en Copacabana y Coroico",institucion="Fundación InternetBolivia.org y Asociación Aguayo",tipo_inst="ONG",anio=2023,
 tipo="Mixto",nivel="C",muestra="219 jóvenes en Copacabana y 108 en Coroico, en talleres",territorio=["Copacabana","Coroico"],
 temas=["inclusion_digital","seguridad_discriminacion_violencia"],
 resumen="Talleres con historias de vida y cuestionarios sobre experiencias de jóvenes en el entorno digital.",
 hallazgos=["Conexiones inestables y dispositivos limitados restringen el aprovechamiento digital.","Un número considerable de jóvenes reporta haber vivido violencias digitales."],
 indicadores=["I031","I029"],url="https://internetbolivia.org/file/2023/07/doc_dd_copacabana.pdf",ingreso="2026-10-18")
add(id="punto-cero-2025",titulo="Camino de Vida en investigación exploratoria: experiencia con jóvenes de comunidades rurales",institucion="Alarcón, Gómez, Ávila y Mercado · UCB Cochabamba, revista Punto Cero",tipo_inst="Academia",anio=2025,
 tipo="Cualitativo",nivel="C",muestra="Jóvenes de comunidades rurales",territorio=["Cochabamba"],
 temas=["educacion_formacion","poblacion_territorio"],
 resumen="Aplica una metodología participativa para explorar proyectos de vida y barreras de inclusión de jóvenes rurales.",
 hallazgos=["Los jóvenes reciben apoyo moral de sus familias, pero enfrentan barreras económicas.","Perciben que la escasa formación escolar les impide acceder a empleos bien pagados, lo que impulsa la migración."],
 indicadores=["I016"],url="https://www.scielo.org.bo/pdf/rpc/v30n51/2224-8838-rpc-30-51-63.pdf",ingreso="2026-11-26")
add(id="dgpj-reportes-2026",titulo="Reportes territoriales de juventudes: los nueve departamentos",institucion="Dirección General Plurinacional de la Juventud",tipo_inst="Estado",anio=2026,
 tipo="Análisis de datos oficiales",nivel="A",muestra="152 indicadores del observatorio por departamento y municipio",territorio=["La Paz","Cochabamba","Santa Cruz","Oruro","Potosí","Chuquisaca","Tarija","Beni","Pando"],
 temas=["autonomia_economica_vivienda","educacion_formacion","calidad_empleo_ingresos","salud_nutricion_bienestar"],
 resumen="Serie de reportes que comparan cada departamento con Bolivia y señalan municipios prioritarios y líneas de política.",
 hallazgos=["Oruro y La Paz tienen las pobrezas juveniles más altas (53,0% y 49,2%).","Cochabamba concentra los peores indicadores de salud mental juvenil.","Beni y Pando tienen las menores coberturas de agua por red y saneamiento."],
 indicadores=["I078","I110","I087","I089"],url="",ingreso="2026-11-30",nota="Aún sin enlace público.")
# cola de revisión
add(id="rev-populi-2026",titulo="Siete de cada 10 jóvenes ganan menos de Bs 2.500 al mes",institucion="El Deber, con análisis de Populi sobre datos del INE",tipo_inst="Medio de comunicación",anio=2026,
 tipo="Nota periodística",nivel="D",muestra="No indica año ni base de datos",territorio=["Nacional"],temas=["calidad_empleo_ingresos","poblacion_territorio"],
 resumen="Nota sobre ingresos bajos y deseo de migrar de jóvenes, con entrevistas.",hallazgos=["Cerca del 70% de los jóvenes ganaría menos de Bs 2.500 al mes."],
 indicadores=["I074"],url="https://bolivianthoughts.com/2026/05/24/jovenes-quieren-irse-de-bolivia/",ingreso="2026-11-28",estado="revision",
 nota="Sugerencia: descartar como estudio. Es una nota de prensa; no identifica la base de datos y la intención de migrar se apoya en siete entrevistas.")
add(id="rev-jubileo-2026",titulo="Estudio sobre pobreza: rostro de mujer, joven y campesino",institucion="Fundación Jubileo",tipo_inst="Fundación",anio=2026,
 tipo="Análisis de datos oficiales",nivel="A",muestra="Datos del INE 2024",territorio=["Nacional"],temas=["autonomia_economica_vivienda"],
 resumen="Análisis de pobreza por área, región, pertenencia indígena y sexo.",hallazgos=["La pobreza moderada rural supera el 53%, frente a 31% urbana."],
 indicadores=["I078","I079"],url="https://www.lostiempos.com/actualidad/economia/20260720/jubileo-afirma-pobreza-tiene-rostro-mujer-joven-campesino",ingreso="2026-11-29",estado="revision",
 nota="Sugerencia: aprobar como contexto. Es relevante, pero no trae cifras propias para jóvenes; falta ubicar el documento original.")
add(id="rev-ops-2026",titulo="Adolescentes de Santa Cruz se forman como líderes en salud sexual y reproductiva",institucion="OPS/OMS Bolivia",tipo_inst="Organismo internacional",anio=2026,
 tipo="Nota institucional",nivel="D",muestra="No aplica",territorio=["Santa Cruz"],temas=["sexualidad_reproduccion_familia"],
 resumen="Nota sobre un programa de formación de adolescentes y la estrategia de atención diferenciada AIDA.",hallazgos=["El país tiene 493 establecimientos certificados en atención diferenciada para adolescentes y jóvenes."],
 indicadores=["I128"],url="https://www.paho.org/es/noticias/10-11-2026-adolescentes-santa-cruz-se-forman-como-lideres-para-promover-sus-derechos-0",ingreso="2026-11-30",estado="revision",
 nota="Sugerencia: guardar como dato de oferta de servicios, no como estudio.")

# ---------------------------------------------------------------- indicadores complementarios
# Indicadores que aparecen en los estudios y no existen en el observatorio. Cada valor viene de un estudio publicado.
C = []
def ind(**k): C.append(k)
ind(codigo="E01",nombre="Insatisfecho con el funcionamiento de la democracia",tema="participacion_ciudadania",
 definicion="Porcentaje de jóvenes que se declara poco o nada satisfecho con cómo funciona la democracia.",
 valores=[dict(valor=52,poblacion="15 a 35 años, panel en línea",territorio="Nacional",anio=2024,estudio="fes-2024"),
          dict(valor=83,poblacion="Jóvenes de cinco ciudades (poco o nada satisfechos)",territorio="La Paz, El Alto, Cochabamba, Santa Cruz y Tarija",anio=2025,estudio="kas-aru-2025")],
 nota="Las dos encuestas usan preguntas y muestras distintas; no deben promediarse.")
ind(codigo="E02",nombre="No se siente representado por ningún líder político",tema="participacion_ciudadania",
 definicion="Porcentaje de jóvenes que no se siente representado por ningún líder o candidato.",
 valores=[dict(valor=43,poblacion="Jóvenes de cinco ciudades",territorio="La Paz, El Alto, Cochabamba, Santa Cruz y Tarija",anio=2025,estudio="kas-aru-2025")])
ind(codigo="E03",nombre="Siente desconfianza hacia la política",tema="participacion_ciudadania",
 definicion="Porcentaje de jóvenes que elige «desconfianza» como el sentimiento que le despierta la política.",
 valores=[dict(valor=41,poblacion="Jóvenes de cinco ciudades",territorio="La Paz, El Alto, Cochabamba, Santa Cruz y Tarija",anio=2025,estudio="kas-aru-2025")])
ind(codigo="E04",nombre="Votaría aunque el voto no fuera obligatorio",tema="participacion_ciudadania",
 definicion="Porcentaje de jóvenes que dice que iría a votar aunque no fuera obligatorio.",
 valores=[dict(valor=71,poblacion="Jóvenes de cinco ciudades",territorio="La Paz, El Alto, Cochabamba, Santa Cruz y Tarija",anio=2025,estudio="kas-aru-2025")])
ind(codigo="E05",nombre="Jóvenes electos a la Asamblea Legislativa",tema="participacion_ciudadania",unidad="escaños",
 definicion="Número de jóvenes que obtuvo un escaño (titular o suplente) en las elecciones generales.",
 valores=[dict(valor=32,poblacion="De 189 candidaturas jóvenes sobre 1.657 en total; la mayoría suplentes",territorio="Nacional",anio=2014,estudio="onu-guia-2025")],
 nota="Dato de 2014; falta actualizarlo con las elecciones de 2020 y 2025 (registros del Órgano Electoral).")
ind(codigo="E06",nombre="Intención de migrar",tema="poblacion_territorio",
 definicion="Porcentaje de jóvenes que quiere irse a vivir a otra ciudad o país.",
 valores=[dict(valor=74.7,poblacion="18 a 35 años, muestreo probabilístico",territorio="Sucre",anio=2025,estudio="sucre-migracion-2025"),
          dict(valor=46,poblacion="Bachilleres de 16 a 18 años (otro 47% dice que quizá)",territorio="Tiraque",anio=2024,estudio="tiraque-2024")],
 nota="El observatorio mide quién ya migró (I011, I012), pero no quién piensa hacerlo.")
ind(codigo="E07",nombre="Ya migró temporalmente por trabajo o estudio",tema="poblacion_territorio",
 definicion="Porcentaje de jóvenes que vivió temporalmente fuera de su municipio.",
 valores=[dict(valor=40.7,poblacion="18 a 35 años",territorio="Sucre",anio=2025,estudio="sucre-migracion-2025")])
ind(codigo="E08",nombre="Gana hasta un salario mínimo",tema="calidad_empleo_ingresos",
 definicion="Porcentaje de jóvenes ocupados cuyo ingreso laboral no supera un salario mínimo nacional.",
 valores=[dict(valor=47,poblacion="Ocupados de 14 a 29 años (Encuesta de Hogares 2021)",territorio="Nacional",anio=2024,estudio="cedla-2024")],
 nota="Podría calcularse en el observatorio con la Encuesta de Hogares, comparando el ingreso con el salario mínimo vigente.")
ind(codigo="E09",nombre="Tiene más formación de la que exige su trabajo",tema="calidad_empleo_ingresos",
 definicion="Porcentaje de jóvenes ocupados cuyo nivel educativo supera el que requiere su puesto (sobrecalificación).",
 valores=[dict(valor=56,poblacion="Ocupados de 14 a 29 años (Encuesta de Hogares 2021)",territorio="Nacional",anio=2024,estudio="cedla-2024")],
 nota="Podría calcularse en el observatorio cruzando nivel educativo y grupo ocupacional.")
ind(codigo="E10",nombre="Desempleados con educación superior",tema="estudio_trabajo_desempleo",
 definicion="Porcentaje de jóvenes desempleados que tiene educación superior.",
 valores=[dict(valor=53,poblacion="Desempleados de 19 a 29 años (Encuesta de Hogares 2021)",territorio="Nacional",anio=2024,estudio="cedla-2024")],
 nota="Podría calcularse en el observatorio con el censo o la ECE.")
ind(codigo="E11",nombre="Trabaja fuera de su área de formación",tema="estudio_trabajo_desempleo",
 definicion="Porcentaje de jóvenes con estudios y experiencia laboral que trabaja en algo distinto a lo que estudió.",
 valores=[dict(valor=73,poblacion="148 jóvenes de 16 a 29 años (estudio exploratorio)",territorio="Amazonía, Chaco y Chiquitanía",anio=2025,estudio="ipdrs-2025")])
ind(codigo="E12",nombre="Empleo juvenil urbano precario",tema="calidad_empleo_ingresos",
 definicion="Porcentaje de jóvenes ocupados urbanos con empleo precario según la clasificación del CEDLA (moderado o extremo).",
 valores=[dict(valor=98.4,poblacion="Ocupados urbanos de 15 a 24 años (Encuestas de Hogares)",territorio="Nacional urbano",anio=2019,estudio="cedla-2021")],
 nota="Usa un índice propio del CEDLA; el observatorio mide sus componentes por separado (contrato, aportes, aguinaldo).")
ind(codigo="E13",nombre="Percibe bullying en su unidad educativa",tema="seguridad_discriminacion_violencia",
 definicion="Porcentaje de estudiantes que reconoce que hay acoso escolar en su colegio.",
 valores=[dict(valor=78.4,poblacion="Estudiantes de secundaria de 20 unidades educativas",territorio="La Paz",anio=2024,estudio="voces-valientes-2024")],
 nota="Las encuestas nacionales (EDSA, EH) no preguntan por violencia escolar.")
ind(codigo="E14",nombre="Sufrió agresiones o acoso por internet",tema="seguridad_discriminacion_violencia",
 definicion="Porcentaje de estudiantes que percibe haber recibido agresiones o acoso en línea.",
 valores=[dict(valor=20.45,poblacion="Estudiantes de unidades educativas",territorio="La Paz",anio=2026,estudio="rostros-violencia-2026")])
ind(codigo="E15",nombre="Vivió abuso sexual facilitado por la tecnología (mujeres)",tema="inclusion_digital",
 definicion="Porcentaje de mujeres que vivió alguna forma de abuso sexual vinculada a la tecnología.",
 valores=[dict(valor=27,poblacion="Mujeres encuestadas, todas las edades",territorio="Nacional",anio=2025,estudio="conectando-2025")],
 nota="El dato publicado no está separado por edad; falta pedir la cifra de mujeres jóvenes.")
ind(codigo="E16",nombre="Discriminación a personas LGBTI en el último año",tema="seguridad_discriminacion_violencia",
 definicion="Porcentaje de personas LGBTI que sufrió discriminación en los últimos 12 meses.",
 valores=[dict(valor=53,poblacion="4.054 participantes, encuesta en línea, todas las edades",territorio="Nacional",anio=2023,estudio="lgbti-2023")],
 nota="No hay cifra publicada para jóvenes; solo el 4% denunció.")
ind(codigo="E17",nombre="Discriminación a jóvenes indígenas",tema="identidad_derechos_civiles",
 definicion="Porcentaje de jóvenes indígenas de 15 a 24 años que reportó haber sufrido discriminación, frente a sus pares no indígenas.",
 valores=[dict(valor=16.1,poblacion="Indígenas de 15 a 24 años (11,6% en no indígenas)",territorio="Nacional",anio=2026,estudio="sitan-2026")],
 nota="El observatorio tiene discriminación general (I135); podría desagregarla por pertenencia indígena.")
ind(codigo="E18",nombre="Siente angustia o ansiedad y no busca apoyo psicológico",tema="salud_nutricion_bienestar",
 definicion="Proporción de adolescentes y jóvenes que dice sentir angustia, depresión o ansiedad sin buscar apoyo profesional.",
 valores=[dict(valor=80,poblacion="Sondeo U-Report, adolescentes y jóvenes (referencial)",territorio="Nacional",anio=2022,estudio="ureport-2022")],
 nota="Sondeo no representativo; usar solo como referencia.")
for c in C: c.setdefault("unidad","%"); c.setdefault("nota","")
for e in E: e.setdefault("estado","publicado"); e.setdefault("nota","")
json.dump({"actualizado":"2026-11-30","temas":T,"niveles":NIV,"evidencia":E,"complementarios":C},open(SALIDA,"w"),ensure_ascii=False,indent=1)
print(len(E), sum(e["estado"]=="publicado" for e in E))

# Indicadores del observatorio por tema (requiere una copia local del repositorio del observatorio)
import csv, glob, collections, os
OBS = str(Path(__file__).resolve().parent.parent)
CAT = os.environ.get("CATALOGO_REPORTES", "")
if os.path.exists(OBS) and os.path.exists(CAT):
    d = json.load(open(SALIDA))
    cat = {r["codigo"]: r for r in csv.DictReader(open(CAT, encoding="utf-8"))}
    cnt = collections.Counter()
    for f in glob.glob(OBS + "/indicadores/i*/ficha.json"):
        fi = json.load(open(f))
        if cat.get(fi["codigo"], {}).get("tipo") == "omitir":
            continue
        for t in fi.get("temas", []):
            cnt[t] += 1
    used = {c for e in d["evidencia"] for c in e["indicadores"]}
    d["indicadores_por_tema"] = {t: cnt.get(t, 0) for t in d["temas"]}
    d["indicadores"] = {c: cat[c]["nombre_corto"] for c in used if c in cat}
    json.dump(d, open(SALIDA, "w"), ensure_ascii=False, indent=1)
