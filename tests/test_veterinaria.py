import unittest
from app.modules.veterinary.orchestrator import VeterinaryDemo, SAMPLE
from app.modules.veterinary.logic_queries import iterar_resolucion
from app.modules.veterinary.analytics import AnalisisVeterinario
class Pruebas(unittest.TestCase):
    def test_flujo(self):
        demo=VeterinaryDemo(); original=SAMPLE.copy(deep=True); self.assertEqual(demo.load_sample()['count'],8); self.assertTrue(SAMPLE.equals(original)); self.assertEqual(demo.query('Gato')['count'],3); self.assertEqual(demo.analytics()['revenue'],795); self.assertEqual(demo.analytics()['average_ticket'],99.38)
        pasos=list(iterar_resolucion(demo.records,'Gato','',100)); self.assertEqual(sum(p['tipo']=='respuesta' for p in pasos),2); self.assertTrue(any(p['tipo']=='fallo' for p in pasos))
    def test_vacio(self):
        self.assertEqual(AnalisisVeterinario([]).resumen()['revenue'],0)
    def test_get(self):
        demo=VeterinaryDemo(); demo.load_sample(); objeto=AnalisisVeterinario(demo.records); copia=objeto.get_registros(); copia.loc[0,'importe']=0; self.assertEqual(objeto.get_registros().loc[0,'importe'],80)
    def test_comparacion(self):
        demo=VeterinaryDemo(); demo.load_sample()
        for filtros in [('', '', None),('Gato','',100),('Inexistente','',None)]:
            resultados=demo.comparar(*filtros)
            for campo in ('cantidad','total','promedio','por_servicio','registros'):
                self.assertEqual(resultados['funcional'][campo],resultados['logico'][campo]); self.assertEqual(resultados['funcional'][campo],resultados['datos'][campo])
        self.assertEqual(len(demo.records),8)
