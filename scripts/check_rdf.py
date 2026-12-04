"""書き出したTurtleとJSON-LDをrdflibで読み、件数と型を確かめ、SPARQLの例を流す"""
import rdflib, pathlib, warnings, logging
logging.disable(logging.NOTSET); D = pathlib.Path(__file__).resolve().parent.parent/'dist'
g = rdflib.Graph().parse(D/'scenes.ttl'); j = rdflib.Graph().parse(D/'scenes.jsonld', format='json-ld'); print('Turtle', len(g), 'JSON-LD', len(j))
bad = [o for o in g.objects() if isinstance(o, rdflib.Literal) and o.ill_typed]; print('型に合わない値', len(bad), bad[:5])
P = "PREFIX sora: <https://subara3.github.io/literary-daylight-japan/ns#> PREFIX dcterms: <http://purl.org/dc/terms/> PREFIX schema: <http://schema.org/> "
for q in ('SELECT (COUNT(*) AS ?n) {?s a sora:Scene}', 'SELECT ?a ?t ?d ?time ?set {?s a sora:Scene; sora:sky sora:sky-sunset; sora:date ?d; sora:time ?time; sora:sunset ?set; dcterms:isPartOf ?w. ?w schema:name ?t; schema:author/schema:name ?a} ORDER BY ?d LIMIT 8', 'SELECT (COUNT(DISTINCT ?p) AS ?n) {?p a schema:Person; schema:sameAs ?x FILTER(STRSTARTS(STR(?x), "http://www.wikidata.org/"))}', 'SELECT ?a (COUNT(?s) AS ?n) {?s sora:winter true; dcterms:isPartOf/schema:author/schema:name ?a} GROUP BY ?a ORDER BY DESC(?n) LIMIT 5'):
    print('--'); [print(*[str(v) for v in r]) for r in g.query(P+q)]
