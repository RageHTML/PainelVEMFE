from sqlmodel import Session, select, Field, SQLModel, Relationship
from sqlalchemy.orm import selectinload
from fastapi import HTTPException, Request
from typing import Optional
from app.database import engine
from datetime import date
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from app.models.clientes import Cliente
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.platypus import Paragraph
from reportlab.lib.pagesizes import A4
from sqlmodel import Session, select
from reportlab.pdfgen import canvas
from num2words import num2words
from datetime import datetime
import re
import json
from pathlib import Path
from fastapi.responses import FileResponse
import random

styles = getSampleStyleSheet()

def nome_ortografico(nome):
  nomes_separados = re.split(r"\s+", nome.strip())
  nome_lista = []

  for parte in nomes_separados:
    nome_corrigido = ""
    
    for indice, letra in enumerate(parte):
      if indice == 0:
        nome_corrigido += letra.upper()
      else:
        nome_corrigido += letra.lower()

    nome_lista.append(nome_corrigido)

  nome_completo = " ".join(nome_lista)
  return nome_completo

def descricao_formatada(descricao):
   
   return descricao

def converter_numero_extenso(valor):
  if valor == None:
    return "sem valor"
  else:
    t = num2words(int(valor), lang='pt_BR')
    return t

def data_extenso():
    dt = datetime.now()
        
    meses = {
        1: "janeiro", 
        2: "fevereiro", 
        3: "março", 
        4: "abril",
        5: "maio", 
        6: "junho", 
        7: "julho", 
        8: "agosto",
        9: "setembro", 
        10: "outubro", 
        11: "novembro", 
        12: "dezembro"
    }
    
    dia = str(dt.day).zfill(2)
    mes = meses[dt.month]
    ano = dt.year
    
    return f"{dia} de {mes} de {ano}"

paragrafo = ParagraphStyle(
    'EstiloCorpo', parent=styles['Normal'], fontSize=12, leading=18, alignment=TA_LEFT
)

titulo = ParagraphStyle(
    'EstiloTitulo', parent=styles['Title'], fontSize=14, leading=18, alignment=TA_LEFT
)

bullet = ParagraphStyle(
    'EstiloBullet', parent=styles['Normal'], fontSize=12, leading=18, alignment=TA_LEFT, bulletText='•'
)

tipo_texto = {'1': paragrafo, '2': titulo, '3': bullet}

titulos_clasulas = {
    '1': 'CLÁUSULA 1ª – DO OBJETO',
    '2': 'CLÁUSULA 2ª – DATA E PRAZO',
    '3': 'CLÁUSULA 3ª – VALOR E PAGAMENTO',
    '4': 'CLÁUSULA 4ª – DAS RESPONSABILIDADES E INDENIZAÇÕES',
    '5': 'CLÁUSULA 5ª – CANCELAMENTO',
    '6': 'CLÁUSULA 6ª – FORO',
}

def texto_clasulas(cliente=None, codigo=None,bairro=None,  endereco=None, numero=None, data=None, hora=None, bairro_festa=None,endereco_festa=None,numero_festa=None,local=None, valor=None, forma_de_pagamento=None, estado=None, tempo=None, porcentagem=None, data_contrato=None):
  dict_textos = {
      'preambulo': (
          f"Pelo presente instrumento particular, de um lado, <b>VEM FESTEJAR "
          f"JP</b>, inscrita no CNPJ sob o nº 34.126.562/0001-06, com sede na "
          f"Av. Henrique Ruffo, nº 223, Jardim Treze de Maio, João Pessoa/PB, "
          f"doravante denominada <b>CONTRATADA</b>, e, de outro lado, "
          f"<b>{cliente}</b>, inscrito(a) no CPF/CNPJ sob o nº "
          f"<b>{codigo}</b>, residente e domiciliado(a) na "
          f"<b>{bairro}, {endereco}, {numero}</b>, doravante denominado(a) <b>CONTRATANTE</b>, "
          f"têm entre si justo e contratado o presente instrumento de "
          f"prestação de serviços e locação de bens móveis, que se regerá "
          f"pelas cláusulas e condições a seguir expostas."
      ),
      'objetos': (
          "O presente contrato tem como objeto a locação dos bens e materiais "
          "decorativos descritos a seguir, que serão disponibilizados para "
          "o evento:"
      ),
      'data_prazo': (
        f"O evento objeto deste contrato será realizado na data de "
        f"<b>{data}</b>, às <b>{hora}</b>, no endereço <b>{bairro_festa},{endereco_festa}, {numero_festa}</b>, "
        f"englobando a montagem do cenário e a prestação dos serviços."
      ),
      'valor_pagemento': (
        f"O valor total ajustado para o presente contrato é de <b>R$ {valor} "
        f"({converter_numero_extenso(valor) if valor else ''})</b>, a ser adimplido mediante de "
        f"<b>{forma_de_pagamento}</b>, constando atualmente como "
        f"<b>{estado}</b>."
      ),
      'declaracao_responsabilidade': (
          "O(A) <b>CONTRATANTE</b> declara-se fiel depositário(a) dos bens "
          "locados e assume integral responsabilidade pela sua conservação "
          "durante todo o período da locação. Em caso de avaria, perda, roubo, "
          "destruição parcial ou total dos itens, o(a) <b>CONTRATANTE</b> "
          "compromete-se a indenizar a <b>CONTRATADA</b> no valor de reposição "
          "de cada material danificado. Para a devida preservação do acervo, "
          "o(a) <b>CONTRATANTE</b> compromete-se a:"
      ),
      'responsabilidades': [
          "Zelar pela integridade dos itens recebidos;",
          (
              "Não molhar, sujar excessivamente ou expor as peças ao sol e "
              "intempéries;"
          ),
          "Não alterar, personalizar ou modificar a estrutura da decoração;",
          (
              "Restituir todos os itens no término do evento nas mesmas "
              "condições em que foram"
          ),
      ],
      'multa': (
        f"Em caso de solicitação de cancelamento pelo(a) <b>CONTRATANTE</b> "
        f"informada com antecedência mínima de <b>{tempo} ({converter_numero_extenso(tempo) if tempo else ''}) "
        f"dias</b> da data do evento, haverá a restituição de "
        f"<b>{porcentagem}% ({converter_numero_extenso(porcentagem) if porcentagem else ''} por cento)</b> do valor pago. "
        f"Decorrido este prazo, o contrato será considerado rescindido sem "
        f"direito a reembolso de qualquer quantia."
      ),
      'forum': [
        (
          "Fica eleito o Foro da Comarca de <b>João Pessoa/PB</b>, com renúncia "
          "expressa de qualquer outro, por mais privilegiado que seja, para "
          "dirimir quaisquer dúvidas, controvérsias ou litígios oriundos do "
          "presente contrato."
        ),
        (
          "E, por estarem assim justos e contratados, assinam o presente "
          "instrumento em 02 (duas) vias de igual teor e forma, para um só "
          "efeito legal."
        ),
        (
          f"<b>João Pessoa/PB, {datetime.today().date()}.</b>"
        ),
      ],
  }

  return dict_textos
 
class Contratos(SQLModel, table=True):
    __tablename__ = "contratos"
    cliente: Optional["Cliente"] = Relationship(back_populates="contrato")
    festa: Optional["Festa"] = Relationship(back_populates="contrato")


    id: int | None = Field(default=None, primary_key=True)
    id_cliente: int | None = Field(default=None, foreign_key="cliente.id")
    valor: float | None
    forma_pagamento: str | None = Field(default=None)
    status: str | None = Field(default="pendente")
    data_pedido: date | None = Field()
    data_entregue: date | None = Field(default=None)
    descricao: str | None = Field(default = None)

def buscar_contratos(nome: str):
    from app.models.clientes import buscar_id_cliente
    id_cliente = buscar_id_cliente(nome)
    with Session(engine) as session:
        statement = (
            select(Contratos)
            .where(Contratos.id_cliente == int(id_cliente))
            .options(
                selectinload(Contratos.cliente),
                selectinload(Contratos.festa)
            )
        )

        resultados = session.exec(statement).all() 
        return resultados

def retornar_contratos(nome: str):
    contratos = buscar_contratos(nome)
    contratos_dict = []
    for c in contratos:
        contratos_dict.append({
            'id_cliente': c.cliente.id,
            'descricao': c.festa.descricao,
            'nome_completo': c.cliente.nome_completo,
            'nome_mae': c.cliente.nome_mae,
            'cpf': c.cliente.cpf,
            'data_nascimento': c.cliente.data_nascimento,
            'endereco': c.cliente.endereco,
            'numero': c.cliente.numero,
            'bairro': c.cliente.bairro,
            'status': c.status,
            'valor': c.valor,
            'forma_pagamento': c.forma_pagamento,
            'data_entregue': c.data_entregue,
            'bairro_festa': c.festa.bairro,
            'endereco_festa': c.festa.endereco,
            'numero_festa': c.festa.numero,
            'descricao': c.festa.descricao
        })
    return contratos_dict
  


async def gerar_contrato(request: Request):

  valores_pdf = {
     "pdf_x": 40,
     "pdf_y": 800
  }

  diretorio_base = Path(__file__).resolve().parent.parent
  pasta_contrato = diretorio_base / "static" / "files"
  pasta_contrato.mkdir(parents=True, exist_ok=True)
  caminho_pdf = pasta_contrato / f"contrato.pdf"
  pdf = canvas.Canvas(str(caminho_pdf), pagesize=A4, verbosity=0)


  def criar_texto(texto, style, valores): 
  
    paragrafo = Paragraph(texto, style)
    
    x_max = 515
    y_max = 800

    _, y_restante = paragrafo.wrapOn(pdf, x_max, y_max)

    if valores["pdf_y"] - y_restante < 80:
      pdf.showPage()  
      valores["pdf_y"] = 800 

    valores["pdf_y"] -= y_restante + 14

    paragrafo.drawOn(pdf, valores["pdf_x"], valores["pdf_y"])
  
  def contrato_preambulo(cliente, codigo, bairro, endereco, numero):
    t = texto_clasulas(cliente=cliente, codigo=codigo, bairro=bairro, endereco=endereco, numero=numero)
    criar_texto(t['preambulo'], tipo_texto["1"], valores_pdf)

  def contrato_objeto(items):
    t = texto_clasulas()
    criar_texto(f"<b>{titulos_clasulas['1']}</b>", tipo_texto["2"], valores_pdf)
    criar_texto(t['objetos'], tipo_texto["1"], valores_pdf)
    for i in items:
      criar_texto(f"{i["quantidade_item"]} {i["nome_item"]} ", tipo_texto["3"], valores_pdf)

  def contrato_data_prazo(data, hora, bairro_festa, endereco_festa, numero_festa):
    if not data or not hora or not bairro_festa or not endereco_festa:
      return None
    else:
      t = texto_clasulas(data=data, hora=hora, bairro_festa=bairro_festa, endereco_festa=endereco_festa, numero_festa=numero_festa)
      criar_texto(f"<b>{titulos_clasulas['2']}</b>", tipo_texto["2"], valores_pdf)
      criar_texto(t['data_prazo'], tipo_texto["1"], valores_pdf)

  def contrato_valor_pagamento(valor, forma_de_pagamento, estado):
    if not valor or not forma_de_pagamento or not estado:
      return None
    else:
      t = texto_clasulas(valor=valor, forma_de_pagamento=forma_de_pagamento, estado=estado)
      criar_texto(f"<b>{titulos_clasulas['3']}</b>", tipo_texto["2"], valores_pdf)
      criar_texto(t['valor_pagemento'], tipo_texto["1"], valores_pdf)

  def contrato_responsabilidade():
    t = texto_clasulas()
    criar_texto(f"<b>{titulos_clasulas['4']}</b>", tipo_texto["2"], valores_pdf)
    criar_texto(t['declaracao_responsabilidade'], tipo_texto["1"],valores_pdf)
    for r in t['responsabilidades']:
      criar_texto(r, tipo_texto["3"], valores_pdf)

  def contrato_multa(tempo, porcentagem):
    t = texto_clasulas(tempo=tempo, porcentagem=porcentagem)
    criar_texto(f"<b>{titulos_clasulas['5']}</b>", tipo_texto["2"], valores_pdf)
    criar_texto(t['multa'], tipo_texto["1"], valores_pdf)

  def contrato_forum():
    data_contrato = data_extenso()
    t = texto_clasulas(data_contrato=data_contrato)
    criar_texto(f"<b>{titulos_clasulas['6']}</b>", tipo_texto["2"],valores_pdf)
    for f in t['forum']:
      criar_texto(f, tipo_texto['1'],valores_pdf)

  campos_dict = await request.json()

  contrato_preambulo(
    nome_ortografico(campos_dict.get("nome_completo")),
    campos_dict.get("cpf"),
    campos_dict.get("bairro"),
    campos_dict.get("endereco"),
    campos_dict.get("numero")
  )

  contrato_objeto(json.loads(campos_dict.get("descricao")))

  contrato_data_prazo(
    campos_dict.get("data_entregue"), 
    "16:00", 
    campos_dict.get("bairro_festa"),
    campos_dict.get("endereco_festa"), 
    campos_dict.get("numero_festa")
  )

  contrato_valor_pagamento(
    campos_dict.get("valor"),
    campos_dict.get("forma_pagamento"),
    campos_dict.get("status")
  )

  contrato_responsabilidade()
  contrato_multa("07", "30")
  contrato_forum()

  pdf.showPage()
  pdf.save()

  return FileResponse(
     path = str(caminho_pdf),
     filename = "contrato.pdf",
     media_type= "application/pdf"
  )


def buscar_id_contrato(nome: str):
    from app.models.clientes import buscar_id_cliente
    id_cliente = buscar_id_cliente(nome)
    with Session(engine) as session:
        statement = select(Contratos).where(Contratos.id_cliente == int(id_cliente))
        resultados = session.exec(statement).all()
        for r in resultados:
            r.id_contrato
        return resultados

async def criar_contrato(request: Request):
    from app.models.festas import criar_festa
    from app.models.universal import transformar_date
    from app.models.clientes import buscar_id_cliente

    items_descricao = request["items"]
  
    campos_dict = request["campos"]

    chave_campos = campos_dict.keys()
    
    for c in chave_campos:
      campo = re.sub("_", " ", c)
      conteudo_campo = campos_dict[f'{c}']

      if conteudo_campo is None and campo != "tema":
        raise HTTPException(detail=f"o {campo} esta vazio, e preciso prenechelo editando", status_code=422)
      
    try:  
        with Session(engine) as session:
            contrato = Contratos(
               id_cliente=buscar_id_cliente(campos_dict.get("nome_completo")), 
               valor=campos_dict.get("valor"), 
               forma_pagamento=campos_dict.get("forma_pagamento"), 
               data_entregue=transformar_date(campos_dict.get("data_entregue"))
              )
            session.add(contrato)
            session.commit()
            session.refresh(contrato)

        criar_festa(
          contrato=contrato,
          contrato_id=contrato.id,
          tema=campos_dict.get("tema"),
          bairro_festa=campos_dict.get("bairro"),
          endereco_festa=campos_dict.get("endereco"), 
          numero_festa=campos_dict.get("numero"), 
          descricao=items_descricao
        )

        raise HTTPException(detail="Cliente cadastrado", status_code="200")
    except Exception as e:
        erro = str(e).replace("\n", "").strip()
        print(erro)