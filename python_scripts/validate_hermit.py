import io
from pathlib import Path
import rdflib
from owlready2 import *

BASE_DIR = Path(__file__).resolve().parent.parent
tbox_path = BASE_DIR / "ontology" / "ontology.owl"
abox_path = BASE_DIR / "python_scripts" / "owl" / "ejemplos.ttl"

# 1. Bloquear SOLO las URIs externas que no vamos a cargar manualmente
for uri_externa in [
    "http://www.opengis.net/ont/geosparql",
    "http://vocab.linkeddata.es/datosabiertos/def/urbanismo-infraestructuras/callejero",
    "https://edint.es/def/catastro/ontology.ttl"
]:
    get_ontology(uri_externa).loaded = True

# 2. Cargar la TBox local normalizando xsd:date y xsd:gYear
tbox_xml = tbox_path.read_text(encoding="utf-8")
tbox_xml = tbox_xml.replace("http://www.w3.org/2001/XMLSchema#date\"", "http://www.w3.org/2001/XMLSchema#dateTime\"")
tbox_xml = tbox_xml.replace("http://www.w3.org/2001/XMLSchema#gYear\"", "http://www.w3.org/2001/XMLSchema#dateTime\"")

onto_base = get_ontology("https://edint.es/def/catastro").load(
    fileobj=io.BytesIO(tbox_xml.encode("utf-8"))
)

# Comprobación rápida de que la TBox se ha cargado con sus clases
print("Clases cargadas en TBox:", list(onto_base.classes()))

# 3. Convertir ejemplos.ttl a RDF/XML y cargarlo
g = rdflib.Graph()
g.parse(str(abox_path), format="turtle")
rdfxml_data = g.serialize(format="xml")

ejemplos = get_ontology("https://edint.es/def/catastro/ejemplos").load(
    fileobj=io.BytesIO(rdfxml_data.encode("utf-8"))
)

# 4. Razonar explícitamente ambas ontologías juntas
sync_reasoner_hermit([onto_base, ejemplos], infer_property_values=True)

print("VALIDACIÓN EXITOSA: La ontología y los ejemplos son consistentes.")