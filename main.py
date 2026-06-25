import pandas as pd
from rdflib import Graph, Namespace, URIRef, Literal
from rdflib.namespace import RDF, RDFS, XSD

# ── Cargar el dataset ──────────────────────────────────────────
print("\n" + "="*60)
print("***** Fase 1: Cargando dataset de estudiantes y universidades *****")
df = pd.read_csv("data/ISOFV163_A8_Anexo.csv")
print(f"Dataset cargado: {len(df)} registros")

# ── Crear el grafo RDF ─────────────────────────────────────────
g = Graph()

# ── Definir namespaces ─────────────────────────────────────────
EDU   = Namespace("http://linked.edu.co/")
SCH   = Namespace("https://schema.org/")
FOAF  = Namespace("http://xmlns.com/foaf/0.1/")

g.bind("edu",    EDU)
g.bind("schema", SCH)
g.bind("foaf",   FOAF)

print("Grafo RDF creado y namespaces registrados.")

# ── Fase 2: Agregar universidades al grafo ─────────────────────
universidades = df[[
    "universidad_codigo",
    "universidad_nombre",
    "universidad_departamento",
    "universidad_tipo",
    "universidad_acreditada",
    "ranking_nacional"
]].drop_duplicates()

for _, row in universidades.iterrows():
    uri = EDU[f"universidad/{row['universidad_codigo']}"]

    g.add((uri, RDF.type,               SCH.CollegeOrUniversity))
    g.add((uri, SCH.name,               Literal(row["universidad_nombre"], lang="es")))
    g.add((uri, SCH.addressRegion,      Literal(row["universidad_departamento"], lang="es")))
    g.add((uri, EDU.tipo,               Literal(row["universidad_tipo"], lang="es")))
    g.add((uri, EDU.acreditada,         Literal(row["universidad_acreditada"], lang="es")))
    g.add((uri, EDU.rankingNacional,    Literal(int(row["ranking_nacional"]), datatype=XSD.integer)))
    
print("\n" + "="*60)
print("***** Fase 2: Universidades agregadas al grafo *****")
print(f"Universidades agregadas: {len(universidades)}")
print(f"Total triples en el grafo: {len(g)}")

# ── Fase 3: Agregar programas al grafo ────────────────────────
programas = df[[
    "universidad_codigo",
    "preferencia_area",
    "modalidad_programa",
]].drop_duplicates()

for _, row in programas.iterrows():
    area_slug = row["preferencia_area"].replace(" ", "_")
    uri_programa = EDU[f"programa/{row['universidad_codigo']}/{area_slug}"]
    uri_universidad = EDU[f"universidad/{row['universidad_codigo']}"]

    g.add((uri_programa, RDF.type,       SCH.EducationalOccupationalProgram))
    g.add((uri_programa, SCH.name,       Literal(row["preferencia_area"], lang="es")))
    g.add((uri_programa, EDU.modalidad,  Literal(row["modalidad_programa"], lang="es")))

    # Relación universidad → tienePrograma → programa
    g.add((uri_universidad, EDU.tienePrograma, uri_programa))

print("\n" + "="*60)
print("***** Fase 3: Programas agregados al grafo *****")
print(f"Programas agregados: {len(programas)}")
print(f"Total triples en el grafo: {len(g)}")

# ── Fase 4: Agregar estudiantes al grafo ──────────────────────
for _, row in df.iterrows():
    uri_estudiante   = EDU[f"estudiante/{row['id_estudiante']}"]
    uri_universidad  = EDU[f"universidad/{row['universidad_codigo']}"]
    area_slug        = row["preferencia_area"].replace(" ", "_")
    uri_programa     = EDU[f"programa/{row['universidad_codigo']}/{area_slug}"]

    g.add((uri_estudiante, RDF.type,            FOAF.Person))
    g.add((uri_estudiante, FOAF.age,            Literal(int(row["edad"]), datatype=XSD.integer)))
    g.add((uri_estudiante, FOAF.gender,         Literal(row["genero"], lang="es")))
    g.add((uri_estudiante, EDU.ciudadOrigen,    Literal(row["ciudad_origen"], lang="es")))
    g.add((uri_estudiante, EDU.estrato,         Literal(int(row["estrato"]), datatype=XSD.integer)))
    g.add((uri_estudiante, EDU.puntajeSaber11,  Literal(float(row["puntaje_saber11"]), datatype=XSD.decimal)))
    g.add((uri_estudiante, EDU.eligioPor,       uri_universidad))
    g.add((uri_estudiante, EDU.prefiere,        uri_programa))

print("\n" + "="*60)
print("***** Fase 4: Estudiantes agregados al grafo *****")
print(f"Estudiantes agregados: {len(df)}")
print(f"Total triples en el grafo: {len(g)}")

# ── Fase 5: Exportar el grafo a Turtle ────────────────────────
output_path = "output/universidades.ttl"
g.serialize(destination=output_path, format="turtle")
print("\n" + "="*60)
print("***** Fase 5: Grafo exportado a formato Turtle *****")
print(f"Grafo exportado en: {output_path}")

# ── Fase 6: Consultas SPARQL ───────────────────────────────────
print("\n" + "="*60)
print("***** Fase 6: Realizando consultas SPARQL sobre el grafo *****")
print("\n" + "="*60)
print("CONSULTAS SPARQL — PATRONES DE COMPORTAMIENTO")
print("="*60)

# Consulta 1: Universidades y cantidad de programas que ofrecen
q1 = """
SELECT ?nombre (COUNT(?programa) AS ?total_programas)
WHERE {
    ?universidad a schema:CollegeOrUniversity ;
                 schema:name ?nombre ;
                 edu:tienePrograma ?programa .
}
GROUP BY ?nombre
ORDER BY DESC(?total_programas)
"""
print("\n📊 Consulta 1: Programas por universidad")
print("-"*60)
for row in g.query(q1):
    print(f"  {row.nombre:<35} → {row.total_programas} programas")

# Consulta 2: Cantidad de estudiantes por área de preferencia
q2 = """
SELECT ?area (COUNT(?estudiante) AS ?total)
WHERE {
    ?estudiante a foaf:Person ;
                edu:prefiere ?programa .
    ?programa schema:name ?area .
}
GROUP BY ?area
ORDER BY DESC(?total)
"""
print("\n📊 Consulta 2: Estudiantes por área de preferencia")
print("-"*60)
for row in g.query(q2):
    print(f"  {row.area:<25} → {row.total} estudiantes")

# Consulta 3: Promedio de puntaje Saber11 por tipo de universidad
q3 = """
SELECT ?tipo (COUNT(?estudiante) AS ?total)
WHERE {
    ?estudiante a foaf:Person ;
                edu:eligioPor ?universidad .
    ?universidad edu:tipo ?tipo .
}
GROUP BY ?tipo
ORDER BY DESC(?total)
"""
print("\n📊 Consulta 3: Estudiantes por tipo de universidad")
print("-"*60)
for row in g.query(q3):
    print(f"  {row.tipo:<15} → {row.total} estudiantes")

# Consulta 4: Distribución de estudiantes por estrato
q4 = """
SELECT ?estrato (COUNT(?estudiante) AS ?total)
WHERE {
    ?estudiante a foaf:Person ;
                edu:estrato ?estrato .
}
GROUP BY ?estrato
ORDER BY ?estrato
"""
print("\n📊 Consulta 4: Estudiantes por estrato socioeconómico")
print("-"*60)
for row in g.query(q4):
    print(f"  Estrato {row.estrato:<5} → {row.total} estudiantes")
    
# Consulta 5: Ciudad de origen vs universidad elegida
q5 = """
SELECT ?ciudad ?nombre_universidad (COUNT(?estudiante) AS ?total)
WHERE {
    ?estudiante a foaf:Person ;
                edu:ciudadOrigen ?ciudad ;
                edu:eligioPor ?universidad .
    ?universidad schema:name ?nombre_universidad .
}
GROUP BY ?ciudad ?nombre_universidad
ORDER BY ?ciudad DESC(?total)
"""
print("\n📊 Consulta 5: Ciudad de origen vs universidad elegida")
print("-"*60)
for row in g.query(q5):
    print(f"  {row.ciudad:<15} → {str(row.nombre_universidad):<35} {row.total} estudiantes")