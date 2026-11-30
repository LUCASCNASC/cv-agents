#!/usr/bin/env python3
"""
generate_company_report.py — Orquestra a extração institucional, tratamento dos dados, injeção no template padronizado e compilação do dossiê em PDF dentro de reports/<empresa>/.

Uso:
    python scripts/generate_company_report.py <URL> [Nome_Empresa] [Setor_Opcional]
"""

import sys
import os
import re
import html
import json
import datetime
from urllib.parse import urlparse
from extract_company_info import crawl_company_site


NOT_FOUND = "Não identificado nas fontes consultadas."


def clean_slug(name):
    slug = re.sub(r"[^\w\s-]", "", name.lower())
    return re.sub(r"[\s_-]+", "-", slug).strip("-")


def _html(value):
    return html.escape(str(value), quote=True)


def _markdown(value):
    text = str(value).replace("\n", " ").replace("\r", " ")
    return re.sub(r"([\\`*_{}\[\]()#+.!|<>~-])", r"\\\1", text)


def _html_list(items):
    if not items:
        items = [NOT_FOUND]
    return "\n".join(f"<li>{_html(item)}</li>" for item in items)


def generate_report(url, company_name=None, sector=None):
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    template_path = os.path.join(base_dir, "templates", "company-report-template.html")
    reports_root = os.path.join(base_dir, "reports")

    # Extração via Playwright
    data = crawl_company_site(url, company_name)
    if data.get("error"):
        raise RuntimeError(f"Falha ao consultar o site {url}: {data['error']}")

    name = company_name or data.get("company_name") or "Empresa"
    clean_name = clean_slug(name)
    if not clean_name:
        clean_name = "empresa"

    company_folder = os.path.join(reports_root, clean_name)

    today = datetime.date.today()
    valid_until_date = today + datetime.timedelta(days=90)
    today_str = today.strftime("%d/%m/%Y")
    valid_until_str = valid_until_date.strftime("%d/%m/%Y")
    sector_value = sector or "Não informado."
    about_text = data.get("meta_description") or NOT_FOUND
    headings = data.get("headings", [])[:12]
    tech_mentions = data.get("tech_ai_mentions", [])[:8]
    company_url = data.get("url", url)
    company_url_label = urlparse(company_url).netloc or company_url
    name_origin = "informado pelo usuário" if company_name else "inferido do domínio do site"
    technology_overview = (
        "Menções encontradas no texto da página; não constituem validação independente."
        if tech_mentions else NOT_FOUND
    )
    suggested_questions = [
        "Quais são os principais produtos e serviços oferecidos atualmente?",
        "Quais desafios de qualidade e tecnologia são prioritários para a equipe?",
        "Quais ferramentas, processos e métricas de qualidade são utilizados?"
    ]

    # Injeção no template HTML
    with open(template_path, "r", encoding="utf-8") as f:
        template = f.read()

    html_values = {
        "{{COMPANY_NAME}}": _html(name),
        "{{COMPANY_NAME_ORIGIN}}": _html(name_origin),
        "{{COMPANY_URL}}": _html(company_url),
        "{{COMPANY_URL_LABEL}}": _html(company_url_label),
        "{{REPORT_DATE}}": _html(today_str),
        "{{VALID_UNTIL}}": _html(valid_until_str),
        "{{TTL_DAYS}}": "90",
        "{{INDUSTRY_SECTOR}}": _html(sector_value),
        "{{FOUNDATION_YEAR}}": NOT_FOUND,
        "{{EMPLOYEE_COUNT}}": NOT_FOUND,
        "{{LEADERSHIP_NAME}}": NOT_FOUND,
        "{{BUSINESS_MODEL}}": NOT_FOUND,
        "{{ABOUT_COMPANY}}": _html(about_text),
        "{{COMPANY_HISTORY}}": NOT_FOUND,
        "{{CURRENT_MOMENT_BULLETS}}": _html_list([NOT_FOUND]),
        "{{PRODUCTS_BULLETS}}": _html_list(headings),
        "{{TECH_AND_AI_OVERVIEW}}": _html(technology_overview),
        "{{TECH_AND_AI_BULLETS}}": _html_list(tech_mentions),
        "{{CLIENTS_AND_PARTNERS_BULLETS}}": _html_list([NOT_FOUND]),
        "{{INTERVIEW_TIPS}}": _html_list(suggested_questions)
    }
    html_content = template
    for placeholder, value in html_values.items():
        html_content = html_content.replace(placeholder, value)
    unresolved = re.findall(r"\{\{[A-Z_]+\}\}", html_content)
    if unresolved:
        raise ValueError(f"Placeholders não substituídos no template: {', '.join(unresolved)}")

    # Gravar HTML do Report
    report_html_path = os.path.join(company_folder, "company-report.html")
    report_md_path = os.path.join(company_folder, "company-report.md")
    markdown_values = {
        "company": json.dumps(name, ensure_ascii=False),
        "website": json.dumps(company_url, ensure_ascii=False),
        "generated_at": json.dumps(today.isoformat()),
        "valid_until": json.dumps(valid_until_date.isoformat()),
        "sector": json.dumps(sector_value, ensure_ascii=False)
    }
    markdown_content = (
        "---\n"
        + "\n".join(f"{key}: {value}" for key, value in markdown_values.items())
        + "\nttl_days: 90\n---\n\n"
        + f"# Dossiê Estratégico: {_markdown(name)}\n\n"
        + f"- **Fonte consultada:** {_markdown(company_url)}\n"
        + f"- **Identificação da empresa:** nome {name_origin}\n"
        + f"- **Data de análise:** {today_str}\n"
        + f"- **Validade:** até {valid_until_str} (90 dias)\n"
        + f"- **Setor:** {_markdown(sector_value)}"
        + (" (informado pelo usuário)" if sector else "") + "\n\n"
        + "Informações não localizadas são marcadas explicitamente. O conteúdo do site é uma fonte não verificada; confirme os dados antes de utilizá-los em uma candidatura.\n\n"
        + f"## 1. Descrição da página\n{_markdown(about_text)}\n\n"
        + "## 2. Títulos encontrados na página (não classificados como produtos)\n"
        + ("\n".join(f"- {_markdown(item)}" for item in headings) if headings else f"- {NOT_FOUND}") + "\n\n"
        + f"## 3. Menções a tecnologia identificadas na página\n{_markdown(technology_overview)}\n\n"
        + ("\n".join(f"- {_markdown(item)}" for item in tech_mentions) if tech_mentions else "") + "\n\n"
        + "## 4. Informações não identificadas\n"
        + f"- História: {NOT_FOUND}\n"
        + f"- Momento atual e notícias: {NOT_FOUND}\n"
        + f"- Clientes e parceiros: {NOT_FOUND}\n"
        + f"- Fundação, porte, liderança e modelo de negócio: {NOT_FOUND}\n\n"
        + "## 5. Perguntas sugeridas para validação na entrevista\n"
        + "\n".join(f"- {_markdown(question)}" for question in suggested_questions) + "\n"
    )

    os.makedirs(company_folder, exist_ok=True)
    with open(report_html_path, "w", encoding="utf-8") as f:
        f.write(html_content)
    with open(report_md_path, "w", encoding="utf-8") as f:
        f.write(markdown_content)

    # Compilar PDF via Chromium
    report_pdf_path = os.path.join(company_folder, "company-report.pdf")
    from generate_pdf import convert_html_to_pdf
    convert_html_to_pdf(report_html_path, report_pdf_path)

    return {
        "folder": company_folder,
        "html": report_html_path,
        "md": report_md_path,
        "pdf": report_pdf_path,
        "generated_at": today.isoformat(),
        "valid_until": valid_until_date.isoformat()
    }

def check_report_freshness(company_dir_or_md):
    """
    Verifica a idade e o status de frescor de um company-report.md existente.
    Retorna dicionário com status ('fresh', 'warning', 'expired'), idade em dias e mensagem.
    """
    if os.path.isdir(company_dir_or_md):
        md_path = os.path.join(company_dir_or_md, "company-report.md")
    else:
        md_path = company_dir_or_md

    if not os.path.isfile(md_path):
        return {
            "exists": False,
            "status": "not_found",
            "age_days": None,
            "message": "Relatório não encontrado."
        }

    with open(md_path, "r", encoding="utf-8", errors="ignore") as f:
        content = f.read()

    # Busca data no frontmatter ou usa mtime do arquivo
    match = re.search(r'generated_at:\s*["\']?(\d{4}-\d{2}-\d{2})["\']?', content)
    if match:
        gen_date = datetime.date.fromisoformat(match.group(1))
    else:
        # Fallback para data de modificação do arquivo
        mtime = os.path.getmtime(md_path)
        gen_date = datetime.date.fromtimestamp(mtime)

    today = datetime.date.today()
    age_days = (today - gen_date).days

    if age_days <= 60:
        status = "fresh"
        msg = f"Relatório válido e recente ({age_days} dias desde a geração). Pronto para uso."
    elif age_days <= 90:
        status = "warning"
        msg = f"Relatório próximo da expiração ({age_days} dias). Válido, mas recomenda-se checar se houve novidades na empresa."
    else:
        status = "expired"
        msg = f"Relatório expirado ({age_days} dias > 90 dias de ciclo). Recomenda-se rodar /company-report para atualizar."

    return {
        "exists": True,
        "status": status,
        "age_days": age_days,
        "generated_at": gen_date.isoformat(),
        "valid_until": (gen_date + datetime.timedelta(days=90)).isoformat(),
        "message": msg
    }

def main():
    if len(sys.argv) < 2:
        print("Uso: python generate_company_report.py <URL> [Nome_Empresa] [Setor]")
        print("Ou:  python generate_company_report.py --check <reports/empresa/>")
        sys.exit(1)

    if sys.argv[1] == "--check":
        if len(sys.argv) < 3:
            print("Informe o caminho da pasta ou markdown do relatório.")
            sys.exit(1)
        res = check_report_freshness(sys.argv[2])
        print(f"Status: {res['status'].upper()}")
        print(f"Idade: {res['age_days']} dias")
        print(f"Mensagem: {res['message']}")
        return

    url = sys.argv[1]
    name = sys.argv[2] if len(sys.argv) > 2 else None
    sector = sys.argv[3] if len(sys.argv) > 3 else None

    res = generate_report(url, name, sector)
    print(f"Sucesso! Relatório gerado em: {res['folder']}")
    print(f"PDF: {res['pdf']}")

if __name__ == "__main__":
    main()
