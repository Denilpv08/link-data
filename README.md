# 🎓 Linked Data — Patrones de Comportamiento Universitario

Proyecto universitario que aplica los principios de **Linked Data** y **Web Semántica** sobre un dataset real de 10.000 estudiantes colombianos, modelando las relaciones entre universidades, programas académicos y estudiantes mediante **RDF**, **URIs** y vocabularios estándar como `schema.org` y `FOAF`. Se incluyen consultas **SPARQL** para identificar patrones de comportamiento en la elección universitaria.

---

## 📁 Estructura del proyecto

```
linked-data-universidad/
│
├── data/
│   └── ISOFV163_A8_Anexo.csv     ← Dataset de 10.000 estudiantes
│
├── output/
│   └── universidades.ttl         ← Grafo RDF exportado en formato Turtle
│
├── main.py                        ← Script principal
└── README.md
```

---

## ⚙️ Requisitos

- Python 3.8 o superior
- pip

### Instalación de dependencias

```bash
pip install rdflib pandas
```

---

## ▶️ Ejecución

```bash
python main.py
```

---

## 📊 Dataset

Archivo: `data/ISOFV163_A8_Anexo.csv`
Registros: **10.000 estudiantes colombianos**

| Columna                    | Descripción                                                          |
| -------------------------- | -------------------------------------------------------------------- |
| `id_estudiante`            | Identificador único del estudiante                                   |
| `edad`                     | Edad del estudiante                                                  |
| `genero`                   | Género (M / F)                                                       |
| `ciudad_origen`            | Ciudad de origen (Bogotá, Medellín, Cali, Barranquilla, Bucaramanga) |
| `departamento_origen`      | Departamento de origen                                               |
| `estrato`                  | Estrato socioeconómico (1 al 6)                                      |
| `puntaje_saber11`          | Puntaje en pruebas Saber 11                                          |
| `preferencia_area`         | Área de conocimiento preferida                                       |
| `universidad_codigo`       | Código único de la universidad                                       |
| `universidad_nombre`       | Nombre de la universidad                                             |
| `universidad_departamento` | Departamento donde está la universidad                               |
| `universidad_tipo`         | Tipo: Pública o Privada                                              |
| `universidad_acreditada`   | Si está acreditada (Sí / No)                                         |
| `ranking_nacional`         | Posición en el ranking nacional                                      |
| `modalidad_programa`       | Modalidad: Presencial, Virtual o Mixta                               |
| `convenio_internacional`   | Si tiene convenio internacional (Sí / No)                            |
| `beca_disponible`          | Si hay beca disponible (Sí / No)                                     |
| `eligio_universidad`       | Si el estudiante eligió esa universidad (Sí / No)                    |

### Universidades del dataset

| Código | Nombre                   | Tipo    | Departamento    |
| ------ | ------------------------ | ------- | --------------- |
| U001   | Universidad Nacional     | Pública | Cundinamarca    |
| U002   | Universidad de los Andes | Privada | Cundinamarca    |
| U003   | Universidad del Valle    | Pública | Valle del Cauca |
| U004   | Universidad de Antioquia | Pública | Antioquia       |
| U005   | Universidad Autónoma     | Privada | Atlántico       |

---

## 🧠 Modelo semántico

### Namespaces utilizados

| Prefijo   | URI                          | Uso                             |
| --------- | ---------------------------- | ------------------------------- |
| `edu:`    | `http://linked.edu.co/`      | Propiedades y entidades propias |
| `schema:` | `https://schema.org/`        | Universidades y programas       |
| `foaf:`   | `http://xmlns.com/foaf/0.1/` | Estudiantes (personas)          |

### Clases definidas

| Clase       | Tipo RDF                                | Descripción                           |
| ----------- | --------------------------------------- | ------------------------------------- |
| Universidad | `schema:CollegeOrUniversity`            | Institución de educación superior     |
| Programa    | `schema:EducationalOccupationalProgram` | Oferta académica por área y modalidad |
| Estudiante  | `foaf:Person`                           | Aspirante universitario               |

### Propiedades definidas

| Propiedad             | Dominio     | Rango       | Descripción                                   |
| --------------------- | ----------- | ----------- | --------------------------------------------- |
| `edu:tienePrograma`   | Universidad | Programa    | Relaciona universidad con su oferta académica |
| `edu:eligioPor`       | Estudiante  | Universidad | Universidad que eligió el estudiante          |
| `edu:prefiere`        | Estudiante  | Programa    | Área y modalidad de preferencia               |
| `edu:tipo`            | Universidad | Literal     | Pública o Privada                             |
| `edu:acreditada`      | Universidad | Literal     | Estado de acreditación                        |
| `edu:rankingNacional` | Universidad | Integer     | Posición en ranking                           |
| `edu:modalidad`       | Programa    | Literal     | Presencial, Virtual o Mixta                   |
| `edu:ciudadOrigen`    | Estudiante  | Literal     | Ciudad de origen                              |
| `edu:estrato`         | Estudiante  | Integer     | Estrato socioeconómico                        |
| `edu:puntajeSaber11`  | Estudiante  | Decimal     | Puntaje pruebas Saber 11                      |

---

## 🔍 Consultas SPARQL incluidas

### Consulta 1 — Programas por universidad

Cuenta cuántos programas ofrece cada universidad.

```sparql
SELECT ?nombre (COUNT(?programa) AS ?total_programas)
WHERE {
    ?universidad a schema:CollegeOrUniversity ;
                 schema:name ?nombre ;
                 edu:tienePrograma ?programa .
}
GROUP BY ?nombre
ORDER BY DESC(?total_programas)
```

### Consulta 2 — Estudiantes por área de preferencia

Identifica qué áreas del conocimiento concentran mayor demanda.

```sparql
SELECT ?area (COUNT(?estudiante) AS ?total)
WHERE {
    ?estudiante a foaf:Person ;
                edu:prefiere ?programa .
    ?programa schema:name ?area .
}
GROUP BY ?area
ORDER BY DESC(?total)
```

### Consulta 3 — Estudiantes por tipo de universidad

Compara la elección entre universidades públicas y privadas.

```sparql
SELECT ?tipo (COUNT(?estudiante) AS ?total)
WHERE {
    ?estudiante a foaf:Person ;
                edu:eligioPor ?universidad .
    ?universidad edu:tipo ?tipo .
}
GROUP BY ?tipo
ORDER BY DESC(?total)
```

### Consulta 4 — Distribución por estrato socioeconómico

Analiza la representación de cada estrato en el dataset.

```sparql
SELECT ?estrato (COUNT(?estudiante) AS ?total)
WHERE {
    ?estudiante a foaf:Person ;
                edu:estrato ?estrato .
}
GROUP BY ?estrato
ORDER BY ?estrato
```

### Consulta 5 — Ciudad de origen vs universidad elegida

Detecta patrones de movilidad estudiantil entre ciudades y universidades.

```sparql
SELECT ?ciudad ?nombre_universidad (COUNT(?estudiante) AS ?total)
WHERE {
    ?estudiante a foaf:Person ;
                edu:ciudadOrigen ?ciudad ;
                edu:eligioPor ?universidad .
    ?universidad schema:name ?nombre_universidad .
}
GROUP BY ?ciudad ?nombre_universidad
ORDER BY ?ciudad DESC(?total)
```

---

## 📈 Resultados obtenidos

| Consulta                  | Hallazgo principal                                             |
| ------------------------- | -------------------------------------------------------------- |
| Programas por universidad | Las 5 universidades ofrecen 5 programas cada una (75 en total) |
| Preferencia por área      | Salud lidera con 2.075 estudiantes (20,75%)                    |
| Tipo de universidad       | 59,83% eligió universidades públicas                           |
| Distribución por estrato  | Distribución uniforme entre 1.635 y 1.710 por estrato          |
| Ciudad vs universidad     | Bogotá tiene la mayor concentración con 2.133 estudiantes      |

---

## 📦 Salida generada

El script genera el archivo `output/universidades.ttl` en formato **Turtle**, compuesto por **80.180 triples RDF**. Este archivo puede ser abierto con herramientas como:

- **Protégé** — editor de ontologías
- **GraphDB** — base de datos de grafos
- **Apache Jena** — framework de web semántica
- Cualquier editor de texto (VS Code, Notepad++)

---

## 📚 Referencias

- Berners-Lee, T. (2006). _Linked data_. W3C. https://www.w3.org/DesignIssues/LinkedData.html
- W3C. (2014). _RDF 1.1 concepts and abstract syntax_. https://www.w3.org/TR/rdf11-concepts/
- W3C. (2013). _SPARQL 1.1 query language_. https://www.w3.org/TR/sparql11-query/
- Schema.org. (2023). _Full hierarchy_. https://schema.org/docs/full.html
- Brickley, D., & Miller, L. (2014). _FOAF vocabulary specification 0.99_. http://xmlns.com/foaf/spec/
