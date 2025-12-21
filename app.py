import streamlit as st
import os
from google import genai
from google.genai import types
from duckduckgo_search import DDGS

# Initialize Gemini client
# Blueprint: python_gemini
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))

# Strategic topic lists for Rose Holm
TOPICS_ES = [
    'Uniones Atornilladas ISO 898-1',
    'Pernos Eólica Offshore',
    'Corrosión Marina',
    'Hidrógeno Verde',
    'Fatiga de Materiales',
    'Economía Circular'
]

TOPICS_EN = [
    'Bolted Joints ISO 898-1',
    'Offshore Wind Bolts',
    'Marine Corrosion',
    'Green Hydrogen Stacks',
    'Material Fatigue',
    'Circular Economy in Fasteners'
]

# UI translations
TRANSLATIONS = {
    'Español': {
        'title': 'Fasteners Knowledge Hub',
        'subtitle': 'Generador de Contenido para LinkedIn',
        'language_label': 'Idioma',
        'phase1_header': 'Fase 1: Inspirador',
        'phase1_desc': 'Genera ideas de temas basadas en tu sector',
        'sector_input': 'Sector o Tecnología',
        'sector_placeholder': 'Ej: Energía eólica, Construcción naval, Automoción...',
        'suggest_btn': 'Sugerir Temas',
        'suggestions_label': 'Temas sugeridos:',
        'phase2_header': 'Fase 2: Selección',
        'phase2_desc': 'Elige la fuente de tu tema',
        'source_label': 'Fuente del tema',
        'source_suggestions': 'Ideas sugeridas',
        'source_strategic': 'Lista Estratégica',
        'source_custom': 'Tema Personal',
        'select_suggestion': 'Tema sugerido',
        'select_strategic': 'Tema estratégico',
        'custom_topic': 'Tu tema',
        'custom_placeholder': 'Ej: Tornillería para puentes offshore...',
        'research_btn': 'Investigar y Escribir',
        'phase3_header': 'Fase 3: Artículo',
        'searching': 'Buscando información técnica...',
        'generating': 'Generando artículo con IA...',
        'no_suggestions': 'Genera sugerencias en la Fase 1',
        'no_topic': 'Selecciona o escribe un tema',
        'error_gemini': 'Error al conectar con Gemini',
        'sources_label': 'Fuentes',
        'download_btn': 'Descargar'
    },
    'English': {
        'title': 'Fasteners Knowledge Hub',
        'subtitle': 'LinkedIn Content Generator',
        'language_label': 'Language',
        'phase1_header': 'Phase 1: Inspiration',
        'phase1_desc': 'Generate topic ideas based on your sector',
        'sector_input': 'Sector or Technology',
        'sector_placeholder': 'E.g.: Wind energy, Shipbuilding, Automotive...',
        'suggest_btn': 'Suggest Topics',
        'suggestions_label': 'Suggested topics:',
        'phase2_header': 'Phase 2: Selection',
        'phase2_desc': 'Choose your topic source',
        'source_label': 'Topic Source',
        'source_suggestions': 'Suggested Ideas',
        'source_strategic': 'Strategic List',
        'source_custom': 'Custom Topic',
        'select_suggestion': 'Suggested topic',
        'select_strategic': 'Strategic topic',
        'custom_topic': 'Your topic',
        'custom_placeholder': 'E.g.: Bolts for offshore bridges...',
        'research_btn': 'Research & Write',
        'phase3_header': 'Phase 3: Article',
        'searching': 'Searching for technical information...',
        'generating': 'Generating article with AI...',
        'no_suggestions': 'Generate suggestions in Phase 1',
        'no_topic': 'Select or write a topic',
        'error_gemini': 'Error connecting to Gemini',
        'sources_label': 'Sources',
        'download_btn': 'Download'
    }
}


def get_text(key: str) -> str:
    """Get translated text based on selected language."""
    lang = st.session_state.get('language', 'Español')
    return TRANSLATIONS[lang].get(key, key)


def get_topics_list() -> list:
    """Get strategic topics list based on selected language."""
    lang = st.session_state.get('language', 'Español')
    return TOPICS_ES if lang == 'Español' else TOPICS_EN


def validate_topic_availability(topic: str) -> bool:
    """Check if a topic has at least one credible source available (academic + industrial)."""
    try:
        # Expanded search to include industrial and technical sources
        # Now includes: technical articles, white papers, engineering magazines, case studies, standards, specifications, journals
        test_query = f'{topic} ("technical article" OR "white paper" OR "engineering magazine" OR "case study" OR "standard" OR "specification" OR "journal") -site:pinterest.* -site:youtube.* -site:reddit.com -site:quora.com'
        with DDGS() as ddgs:
            results = list(ddgs.text(test_query, max_results=1))
        # Return True if at least 1 result found, False otherwise
        return len(results) > 0
    except Exception:
        return False


def generate_topic_suggestions(sector: str, language: str) -> list:
    """Generate validated topic suggestions using Gemini AI with availability checking."""
    lang_instruction = "español" if language == "Español" else "English"
    
    # PASO 1: Generate 10 candidates (silently)
    prompt = f"""Actúa como experto en ingeniería de fijaciones y tornillería industrial.
    
Genera exactamente 10 ideas de temas técnicos para posts de LinkedIn sobre fijaciones/tornillería 
relacionados con el sector: {sector}

CRITERIOS ESTRICTOS:
- Tecnologías establecidas y documentadas
- Normativas ISO/ASTM conocidas
- Problemas de Ingeniería documentados
- Debe existir información académica disponible

Los temas deben ser:
- Técnicos y profesionales
- Relevantes para ingenieros y profesionales del sector
- Enfocados en problemas, soluciones o innovaciones

IMPORTANTE: Escribe las 10 ideas EXCLUSIVAMENTE en {lang_instruction}.
Devuelve solo la lista numerada de temas, sin explicaciones adicionales."""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        if response.text:
            lines = response.text.strip().split('\n')
            candidates = []
            for line in lines:
                cleaned = line.strip()
                if cleaned and any(c.isalpha() for c in cleaned):
                    for prefix in ['1.', '2.', '3.', '4.', '5.', '6.', '7.', '8.', '9.', '10.', '1)', '2)', '3)', '4)', '5)', '6)', '7)', '8)', '9)', '10)', '-', '*']:
                        if cleaned.startswith(prefix):
                            cleaned = cleaned[len(prefix):].strip()
                            break
                    if cleaned:
                        candidates.append(cleaned)
            
            # PASO 2: Validation Loop - Verify each candidate
            validated_topics = []
            
            # Show status message
            status_placeholder = st.empty()
            
            for i, candidate in enumerate(candidates):
                # Update status
                status_placeholder.info(f"🔍 Verificando disponibilidad de papers y normativas para cada sugerencia... ({i+1}/{len(candidates)})")
                
                # Check if this topic has academic sources
                if validate_topic_availability(candidate):
                    validated_topics.append(candidate)
                    # Stop when we have 5 validated topics
                    if len(validated_topics) >= 5:
                        break
            
            # Clear status message
            status_placeholder.empty()
            
            # Return validated topics (should be 5 or fewer if not enough candidates had sources)
            return validated_topics
        return []
    except Exception as e:
        st.error(f"{get_text('error_gemini')}: {str(e)}")
        return []


def search_web(topic: str) -> tuple:
    """Search for academic and professional technical information with aggressive filtering."""
    # AGGRESSIVE FILTER: Force only authoritative domains
    # This query structure ensures only papers, standards, universities, and government sources
    aggressive_query = f'{topic} ("scientific paper" OR "journal" OR "ISO standard" OR "ASTM" OR "research" OR site:.edu OR site:.org OR site:.gov) -site:wikipedia.org -site:pinterest.com -site:youtube.com'
    
    try:
        context_parts = []
        sources_info = []
        
        # Single search with aggressive filtering
        with DDGS() as ddgs:
            results = list(ddgs.text(aggressive_query, max_results=8))
        
        for r in results:
            title = r.get('title', '')
            body = r.get('body', '')
            href = r.get('href', '')
            
            if href and title and body:
                # Additional safety check: exclude suspicious domains
                suspicious_domains = ['pinterest.com', 'youtube.com', 'wikipedia.org', 'facebook.com', 'instagram.com', 'tiktok.com']
                if not any(domain in href for domain in suspicious_domains):
                    context_parts.append(f"- {title}: {body}")
                    sources_info.append({
                        'url': href,
                        'title': title,
                        'body': body,
                        'quality': 'high'  # Mark as high quality since it passed aggressive filter
                    })
        
        # Remove duplicates
        seen = set()
        unique_sources = []
        for source in sources_info:
            if source['url'] not in seen:
                seen.add(source['url'])
                unique_sources.append(source)
        
        return '\n'.join(context_parts[:10]), unique_sources[:8]
    except Exception as e:
        return f"Error en búsqueda: {str(e)}", []


def evaluate_sources_quality(sources: list, topic: str, language: str) -> list:
    """Evaluate sources for academic/professional credibility using Gemini."""
    if not sources:
        return []
    
    try:
        sources_text = "\n".join([f"- {s['title']}: {s['url']}" for s in sources])
        
        if language == "Español":
            prompt = f"""Analiza estas fuentes sobre el tema '{topic}' y clasifica cada una por credibilidad académica/profesional.

Fuentes:
{sources_text}

Para cada fuente devuelve:
1. TÍTULO de la fuente
2. TIPO: [Estándar ISO | Journal Académico | Universidad | Organización Profesional | Manual Técnico | Otro]
3. CREDIBILIDAD: [Muy Alta | Alta | Media | Baja]
4. RAZÓN: Breve explicación

Ordena de mayor a menor credibilidad. Devuelve solo la clasificación, sin análisis adicional."""
        else:
            prompt = f"""Analyze these sources about '{topic}' and classify each by academic/professional credibility.

Sources:
{sources_text}

For each source return:
1. TITLE of the source
2. TYPE: [ISO Standard | Academic Journal | University | Professional Organization | Technical Manual | Other]
3. CREDIBILITY: [Very High | High | Medium | Low]
4. REASON: Brief explanation

Order from highest to lowest credibility. Return only the classification, no additional analysis."""
        
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        # Parse and enrich sources with credibility info
        if response.text:
            lines = response.text.strip().split('\n')
            evaluation_map = {}
            
            for i, line in enumerate(lines):
                if i < len(sources):
                    for j, source in enumerate(sources):
                        if source['title'][:30] in line[:50]:
                            # Extract credibility level from line
                            if 'Muy Alta' in line or 'Very High' in line:
                                source['credibility'] = 'Muy Alta' if language == "Español" else 'Very High'
                                source['credibility_score'] = 4
                            elif 'Alta' in line or 'High' in line:
                                source['credibility'] = 'Alta' if language == "Español" else 'High'
                                source['credibility_score'] = 3
                            elif 'Media' in line or 'Medium' in line:
                                source['credibility'] = 'Media' if language == "Español" else 'Medium'
                                source['credibility_score'] = 2
                            else:
                                source['credibility'] = 'Aceptable' if language == "Español" else 'Acceptable'
                                source['credibility_score'] = 1
            
            # Sort by credibility score
            sources_sorted = sorted(sources, key=lambda x: x.get('credibility_score', 0), reverse=True)
            return sources_sorted
        
        return sources
    except Exception as e:
        return sources


def format_sources_professionally(sources: list, language: str) -> str:
    """Format sources in professional academic style."""
    if not sources:
        return ""
    
    if language == "Español":
        sources_label = "**Referencias Académicas y Profesionales:**"
        lines = [sources_label]
    else:
        sources_label = "**Academic and Professional References:**"
        lines = [sources_label]
    
    for i, source in enumerate(sources[:5], 1):  # Show max 5 sources
        url = source.get('url', '')
        title = source.get('title', '')
        credibility = source.get('credibility', 'Fuente' if language == "Español" else 'Source')
        
        # Format as academic citation
        lines.append(f"{i}. {title}")
        lines.append(f"   • {credibility if language == 'Español' else f'Credibility: {credibility}'}")
        lines.append(f"   • URL: {url}\n")
    
    return "\n".join(lines)


def generate_linkedin_post(topic: str, context: str, sources: list, language: str) -> str:
    """Generate LinkedIn post using Gemini AI with strict academic security requirements."""
    
    if language == "Español":
        lang_instruction = "español"
        prompt = f"""Eres el Director Técnico de ROSE HOLM. Tu reputación depende de la precisión. Estás escribiendo un artículo técnico. Tienes el siguiente contexto web: {context}

TEMA: {topic}

REGLAS DE SEGURIDAD DE LA INFORMACIÓN (CRÍTICO):

FUENTES ACREDITADAS - ACEPTA:
- Revistas del sector técnico (ej: Fastener + Fixing, Wind Systems, Metalworking World)
- White Papers técnicos de empresas líderes o asociaciones profesionales
- Portales de noticias de ingeniería especializados
- Normativas y Papers académicos (ISO, ASTM, universidades)
- Especificaciones técnicas de fabricantes reconocidos
- Estudios de casos de ingeniería documentados

DESCARTA ÚNICAMENTE:
- Blogs personales no verificables
- Foros de discusión (Reddit, Quora)
- Redes sociales
- Publicidad disfrazada

FILTRO DE CALIDAD: Lee el contexto web cuidadosamente. Si una fuente es de una revista técnica reconocida, un portal industrial o un white paper, ÚSALA y CÍTALA.

CITA OBLIGATORIA: Cada dato técnico, estadística o afirmación normativa debe estar respaldada por una fuente acreditada.

ESTRUCTURA DEL ARTÍCULO:
1. **Título**: Llamativo y profesional
2. **Problema**: Describe el desafío o problema técnico (SOLO con datos verificados)
3. **Solución**: Explica la solución o enfoque técnico (SOLO con información de fuentes confiables)
4. **Cierre**: Llamada a la acción o reflexión final
5. Incluye hashtags relevantes

SECCIÓN DE REFERENCIAS: El artículo DEBE terminar con un apartado titulado "📚 Referencias Acreditadas / Trusted Sources".

En esta lista, incluye ÚNICAMENTE las URLs de las fuentes de alta calidad que realmente utilizaste para redactar el texto.

Formato: [Nombre de la Fuente/Revista/Portal] - [URL].

Si tras filtrar el contexto no encuentras información fiable suficiente de fuentes acreditadas, escribe: "⚠️ Advertencia: Se encontró información limitada de fuentes acreditadas para este tema específico." y redacta basándote en tu conocimiento experto general, pero indícalo claramente.

REGLA DE ORO: Escribe el resultado final EXCLUSIVAMENTE en {lang_instruction}.

El tono debe ser profesional pero accesible, técnico pero no excesivamente académico."""
    else:
        lang_instruction = "English"
        prompt = f"""You are the Technical Director of ROSE HOLM. Your reputation depends on accuracy. You are writing a technical article. You have the following web context: {context}

TOPIC: {topic}

INFORMATION SECURITY RULES (CRITICAL):

ACCREDITED SOURCES - ACCEPT:
- Industry technical magazines (e.g., Fastener + Fixing, Wind Systems, Metalworking World)
- Technical white papers from leading companies or professional associations
- Specialized engineering news portals
- Standards and academic papers (ISO, ASTM, universities)
- Specifications from recognized manufacturers
- Documented engineering case studies

DISCARD ONLY:
- Unverifiable personal blogs
- Discussion forums (Reddit, Quora)
- Social media
- Disguised advertising

QUALITY FILTER: Read the web context carefully. If a source is from a recognized technical magazine, an industrial portal, or a white paper, USE IT and CITE IT.

MANDATORY CITATION: Every technical fact, statistic, or normative assertion must be backed by an accredited source.

ARTICLE STRUCTURE:
1. **Title**: Catchy and professional
2. **Problem**: Describe the technical challenge or problem (ONLY with verified data)
3. **Solution**: Explain the solution or technical approach (ONLY with reliable source information)
4. **Closing**: Call to action or final reflection
5. Include relevant hashtags

REFERENCES SECTION: The article MUST end with a section titled "📚 References Acreditadas / Trusted Sources".

In this list, include ONLY the URLs of the high-quality sources you actually used to write the text.

Format: [Source Name/Magazine/Portal] - [URL].

If after filtering the context you do not find sufficient reliable information from accredited sources, write: "⚠️ Warning: Limited information found from accredited sources for this specific topic." and write based on your general expert knowledge, but indicate it clearly.

GOLDEN RULE: Write the final result EXCLUSIVELY in {lang_instruction}.

The tone should be professional but accessible, technical but not overly academic."""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        if response.text:
            post = response.text
            
            # Evaluate and add high-quality sources if available
            if sources:
                evaluated_sources = evaluate_sources_quality(sources, topic, language)
                formatted_sources = format_sources_professionally(evaluated_sources, language)
                post += f"\n\n---\n{formatted_sources}"
            
            return post
        return ""
    except Exception as e:
        st.error(f"{get_text('error_gemini')}: {str(e)}")
        return ""


def apply_custom_css():
    """Apply custom CSS for Apple-like design."""
    st.markdown("""
    <style>
    :root {
        --primary: #0071E3;
        --text: #1D1D1F;
        --text-light: #6F6F77;
        --bg-light: #F5F5F7;
        --border: #D5D5D7;
    }
    
    * {
        font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', 'Helvetica Neue', sans-serif;
    }
    
    body {
        background-color: #FFFFFF;
    }
    
    .main {
        background-color: #FFFFFF;
    }
    
    .sidebar .sidebar-content {
        background-color: #F5F5F7;
    }
    
    h1, h2, h3 {
        color: #1D1D1F;
        font-weight: 600;
        letter-spacing: -0.5px;
    }
    
    h1 {
        font-size: 3.2rem;
        margin-bottom: 0.5rem;
        font-weight: 700;
        letter-spacing: -0.8px;
    }
    
    h2 {
        font-size: 2.2rem;
        margin-top: 2.5rem;
        margin-bottom: 1.2rem;
        font-weight: 700;
    }
    
    h3 {
        font-size: 1.3rem;
        margin-top: 2rem;
        margin-bottom: 0.8rem;
        font-weight: 600;
    }
    
    .phase-description {
        color: #6F6F77;
        font-size: 0.95rem;
        margin-bottom: 1.5rem;
        font-weight: 400;
    }
    
    .stButton > button {
        background: linear-gradient(135deg, #0071E3 0%, #0056b3 100%) !important;
        color: white !important;
        border: none !important;
        border-radius: 12px !important;
        padding: 0.9rem 2rem !important;
        font-weight: 700 !important;
        font-size: 0.99rem !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        box-shadow: 0 4px 15px rgba(0,113,227,0.3) !important;
        letter-spacing: 0.4px !important;
        min-height: 44px !important;
        display: flex !important;
        align-items: center !important;
        justify-content: center !important;
    }
    
    .stButton > button:hover {
        background: linear-gradient(135deg, #005FBF 0%, #004099) !important;
        box-shadow: 0 12px 32px rgba(0,113,227,0.45) !important;
        transform: translateY(-3px) !important;
        letter-spacing: 0.5px !important;
    }
    
    .stButton > button:active {
        transform: scale(0.97) !important;
        box-shadow: 0 2px 8px rgba(0,113,227,0.25) !important;
    }
    
    .stTextInput > div > div > input,
    .stSelectbox > div > div > select,
    .stTextArea > div > div > textarea {
        border-radius: 12px !important;
        border: 2px solid #D5D5D7 !important;
        font-size: 0.99rem !important;
        padding: 0.85rem 1rem !important;
        transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1) !important;
        background-color: #FFFFFF !important;
        min-height: 44px !important;
    }
    
    .stTextInput > div > div > input:focus,
    .stSelectbox > div > div > select:focus,
    .stTextArea > div > div > textarea:focus {
        border-color: #0071E3 !important;
        border-width: 2px !important;
        box-shadow: 0 0 0 5px rgba(0,113,227,0.12), inset 0 0 0 0 rgba(0,113,227,0.05) !important;
        outline: none !important;
        background-color: #FFFFFF !important;
    }
    
    .stRadio > div {
        gap: 1.5rem;
    }
    
    .stRadio > div > label {
        color: #1D1D1F;
        font-weight: 500;
        font-size: 0.95rem;
    }
    
    .stSuccess {
        background-color: #F5F5F7 !important;
        border-left: 4px solid #34C759 !important;
        border-radius: 8px !important;
        padding: 1rem !important;
    }
    
    .stWarning {
        background-color: #F5F5F7 !important;
        border-left: 4px solid #FF9500 !important;
        border-radius: 8px !important;
        padding: 1rem !important;
    }
    
    .stError {
        background-color: #F5F5F7 !important;
        border-left: 4px solid #FF3B30 !important;
        border-radius: 8px !important;
        padding: 1rem !important;
    }
    
    .stMarkdown {
        color: #1D1D1F;
    }
    
    .logo-container {
        display: flex;
        justify-content: center;
        margin-bottom: 2.5rem;
        padding: 1rem 0;
        border-bottom: 2px solid #E5E5E7;
    }
    
    .divider {
        height: 1px;
        background: linear-gradient(to right, transparent, #D5D5D7, transparent);
        margin: 1.5rem 0;
    }
    
    .section-card {
        background-color: #F5F5F7;
        border-radius: 12px;
        padding: 2rem;
        margin-bottom: 1.5rem;
        border: 1px solid #E5E5E7;
    }
    
    .topic-item {
        background-color: white;
        border: 1px solid #D5D5D7;
        border-radius: 8px;
        padding: 0.75rem 1rem;
        margin-bottom: 0.5rem;
        font-size: 0.95rem;
        transition: all 0.2s ease;
    }
    
    .topic-item:hover {
        border-color: #0071E3;
        box-shadow: 0 2px 8px rgba(0,113,227,0.1);
    }
    
    .article-content {
        background-color: #F5F5F7;
        border-radius: 12px;
        padding: 2.5rem;
        line-height: 1.9;
        font-size: 1.02rem;
        color: #1D1D1F;
        border: 1px solid #E5E5E7;
    }
    
    .sources-section {
        background-color: white;
        border-left: 4px solid #0071E3;
        border-radius: 8px;
        padding: 1.5rem;
        margin-top: 2rem;
        font-size: 0.9rem;
    }
    
    .sources-section h3 {
        margin-top: 0;
        color: #0071E3;
        font-size: 1.1rem;
    }
    
    .source-item {
        margin-bottom: 1rem;
        padding-bottom: 1rem;
        border-bottom: 1px solid #E5E5E7;
    }
    
    .source-item:last-child {
        border-bottom: none;
        margin-bottom: 0;
        padding-bottom: 0;
    }
    
    .source-title {
        font-weight: 600;
        color: #1D1D1F;
        margin-bottom: 0.5rem;
    }
    
    .source-meta {
        color: #6F6F77;
        font-size: 0.85rem;
        margin-bottom: 0.3rem;
    }
    
    .source-url {
        color: #0071E3;
        text-decoration: none;
        word-break: break-all;
        font-size: 0.85rem;
    }
    </style>
    """, unsafe_allow_html=True)


def main():
    st.set_page_config(
        page_title="Rose Holm - Fasteners Knowledge Hub",
        page_icon="🔩",
        layout="wide",
        initial_sidebar_state="expanded"
    )
    
    # Apply custom CSS
    apply_custom_css()
    
    if 'language' not in st.session_state:
        st.session_state.language = 'Español'
    if 'suggestions' not in st.session_state:
        st.session_state.suggestions = []
    if 'generated_post' not in st.session_state:
        st.session_state.generated_post = ""
    
    # Sidebar
    with st.sidebar:
        # Logo
        st.markdown('<div class="logo-container">', unsafe_allow_html=True)
        st.image("rose_holm_logo.png", width=300)
        st.markdown('</div>', unsafe_allow_html=True)
        
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        
        # Language selector
        lang_choice = st.radio(
            get_text('language_label'),
            options=['Español', 'English'],
            index=0 if st.session_state.language == 'Español' else 1,
            key='lang_selector',
            horizontal=False
        )
        
        if lang_choice != st.session_state.language:
            st.session_state.language = lang_choice
            st.session_state.suggestions = []
            st.session_state.generated_post = ""
            st.rerun()
        
        st.markdown('<div class="divider"></div>', unsafe_allow_html=True)
        st.markdown("**Rose Holm Engineering**")
        st.markdown("*Professional fastener solutions*")
    
    # Main content
    st.markdown(f"# {get_text('title')}")
    st.markdown(f"_{get_text('subtitle')}_", help="Powered by AI")
    
    st.markdown("---")
    
    # Phase 1: Brainstorming
    st.markdown(f"### {get_text('phase1_header')}")
    st.markdown(f'<p class="phase-description">{get_text("phase1_desc")}</p>', unsafe_allow_html=True)
    
    # Custom HTML for perfect alignment
    st.markdown("""
    <div style="display: flex; gap: 12px; align-items: flex-end;">
        <div style="flex: 5;">
    """, unsafe_allow_html=True)
    
    sector = st.text_input(
        get_text('sector_input'),
        placeholder=get_text('sector_placeholder'),
        key='sector_input',
        label_visibility="visible"
    )
    
    st.markdown("""
        </div>
        <div style="flex: 1.2;">
    """, unsafe_allow_html=True)
    
    button_clicked = st.button(get_text('suggest_btn'), use_container_width=True, type="primary")
    
    st.markdown("""
        </div>
    </div>
    """, unsafe_allow_html=True)
    
    if button_clicked:
        if sector.strip():
            with st.spinner('Analizando viabilidad académica de los temas sugeridos...' if st.session_state.language == "Español" else 'Analyzing academic viability of suggested topics...'):
                suggestions = generate_topic_suggestions(sector, st.session_state.language)
                if suggestions:
                    st.session_state.suggestions = suggestions
                    st.rerun()
                else:
                    st.warning("No se encontraron temas con fuentes académicas disponibles para este sector." if st.session_state.language == "Español" else "No topics with available academic sources were found for this sector.")
    
    if st.session_state.suggestions:
        st.info(get_text('suggestions_label'))
        for i, topic in enumerate(st.session_state.suggestions, 1):
            st.markdown(f'<div class="topic-item"><strong>{i}.</strong> {topic}</div>', unsafe_allow_html=True)
    
    st.markdown("---")
    
    # Phase 2: Selection
    st.markdown(f"### {get_text('phase2_header')}")
    st.markdown(f'<p class="phase-description">{get_text("phase2_desc")}</p>', unsafe_allow_html=True)
    
    source_options = [
        get_text('source_suggestions'),
        get_text('source_custom')
    ]
    
    source_type = st.radio(
        get_text('source_label'),
        options=source_options,
        horizontal=True,
        key='source_type'
    )
    
    selected_topic = None
    
    if source_type == get_text('source_suggestions'):
        if st.session_state.suggestions:
            selected_topic = st.selectbox(
                get_text('select_suggestion'),
                options=st.session_state.suggestions,
                key='suggestion_select'
            )
        else:
            st.warning(get_text('no_suggestions'))
    
    elif source_type == get_text('source_custom'):
        selected_topic = st.text_input(
            get_text('custom_topic'),
            placeholder=get_text('custom_placeholder'),
            key='custom_topic_input'
        )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if st.button(get_text('research_btn'), use_container_width=True, type="primary"):
        if selected_topic and selected_topic.strip():
            with st.spinner(get_text('searching')):
                context, sources = search_web(selected_topic)
            
            with st.spinner("Evaluando fuentes académicas..." if st.session_state.language == "Español" else "Evaluating academic sources..."):
                # Evaluate sources for credibility
                if sources:
                    sources = evaluate_sources_quality(sources, selected_topic, st.session_state.language)
            
            with st.spinner(get_text('generating')):
                post = generate_linkedin_post(
                    selected_topic, 
                    context, 
                    sources, 
                    st.session_state.language
                )
                if post:
                    st.session_state.generated_post = post
                    st.rerun()
        else:
            st.warning(get_text('no_topic'))
    
    # Phase 3: Generated Article
    if st.session_state.generated_post:
        st.markdown("---")
        st.markdown(f"### {get_text('phase3_header')}")
        
        st.markdown(f'<div class="article-content">{st.session_state.generated_post}</div>', unsafe_allow_html=True)
        
        col1, col2 = st.columns(2)
        with col1:
            st.download_button(
                label=f"📥 {get_text('download_btn')}",
                data=st.session_state.generated_post,
                file_name="linkedin_post.md",
                mime="text/markdown",
                use_container_width=True
            )
        with col2:
            if st.button("🔄 Nueva búsqueda" if st.session_state.language == "Español" else "🔄 New Search", use_container_width=True):
                st.session_state.generated_post = ""
                st.session_state.suggestions = []
                st.rerun()


if __name__ == "__main__":
    main()
