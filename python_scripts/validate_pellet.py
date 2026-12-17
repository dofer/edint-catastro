import io
from rdflib import Graph, OWL
from owlready2 import World, sync_reasoner_pellet, OwlReadyInconsistentOntologyError
from pathlib import Path

def razonar_ttl_con_owlready2(tbox: str, abox: str) -> Graph:
    """
    1. Lee un .ttl con rdflib
    2. Ejecuta Pellet en owlready2 (soporta xsd:date, a diferencia de HermiT)
    3. Devuelve un grafo rdflib enriquecido con todas las tripletas inferidas
    """


    # 1. Cargar TBox (XML) y ABox (Turtle) juntas en rdflib
    g_entrada = Graph()
    g_entrada.parse(tbox, format="xml")
    g_entrada.parse(abox, format="turtle")  # <-- Aquí es donde realmente se lee instances.ttl

    # Opcional pero muy recomendable: quitar owl:imports para que owlready2 
    # no intente conectarse a internet a descargar URLs que ya cargaste en tbox
    for s, p, o in list(g_entrada.triples((None, OWL.imports, None))):
        g_entrada.remove((s, p, o))

    nt_bytes = io.BytesIO(g_entrada.serialize(format="nt").encode("utf-8"))

    # 2. Cargar el flujo N-Triples combinado en owlready2
    # El texto de get_ontology() es solo un identificador URI ficticio en memoria (debe ser str)
    mundo = World()
    mundo.get_ontology("https://edint.es/def/catastro/ejemplo#").load(
        fileobj=nt_bytes, format="ntriples"
    )

   
    with mundo:
        # sync_reasoner(mundo) -> Usa HermiT (falla si hay literales xsd:date)
        # sync_reasoner_pellet(...) -> Usa Pellet (soporta xsd:date e infiere propiedades)
     try:
        sync_reasoner_pellet(
            mundo,
            infer_property_values=True,
            infer_data_property_values=True,
            debug=2  # <-- Activa "pellet explain" automáticamente si hay inconsistencia
        )
     except OwlReadyInconsistentOntologyError as e:
        print("\n=== EXPLICACIÓN DE LA INCONSISTENCIA (PELLET EXPLAIN) ===")
        print(e)
        raise e
    # 3. Volcar el grafo ya razonado de vuelta a rdflib
    grafo_inferido = mundo.as_rdflib_graph()
    return g_entrada, grafo_inferido

if __name__ == "__main__":
    # Ruta absoluta de la carpeta raíz 'edint-catastro' (padre de 'python/')
    ROOT_DIR = Path(__file__).resolve().parent.parent

    tbox = ROOT_DIR / "ontology" / "ontology.owl"
    abox = ROOT_DIR / "python_scripts" / "owl" / "ejemplos.ttl"
    
    g_original, g_inferido = razonar_ttl_con_owlready2(tbox, abox)
    print('Ontología válida')
    # Diferencia de grafos en rdflib: deja solo las tripletas deducidas por el razonador
    #g_solo_nuevas = g_inferido - g_original
    #for prefijo, namespace in g_original.namespaces():
    #    g_solo_nuevas.bind(prefijo, namespace)

    #print(f"Tripletas originales: {len(g_original)}")
    #print(f"Tripletas totales tras razonar: {len(g_inferido)}")
    #print(f"Tripletas nuevas inferidas: {len(g_solo_nuevas)}\n")

    #print("=== 1. SOLO TRIPLETAS NUEVAS INFERIDAS (Turtle) ===")
    #print(g_solo_nuevas.serialize(format="turtle"))

    #print("=== 2. GRAFO COMPLETO INFERIDO (Turtle) ===")
    #print(g_inferido.serialize(format="turtle"))