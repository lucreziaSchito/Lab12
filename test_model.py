from model.model import Model

model = Model()
grafo = model.G
model.build_weighted_graph(2000)
print(grafo)
print(grafo.edges.data("weight"))