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
        'title': '🔩 Fasteners Knowledge Hub',
        'subtitle': 'Generador de Contenido para LinkedIn - Rose Holm',
        'language_label': 'Idioma / Language',
        'phase1_header': '💡 Fase 1: Inspirador (Brainstorming)',
        'sector_input': 'Sector / Tecnología',
        'sector_placeholder': 'Ej: Energía eólica, Construcción naval, Automoción...',
        'suggest_btn': 'Sugerir Temas',
        'suggestions_label': 'Temas sugeridos:',
        'phase2_header': '📝 Fase 2: Selección de Tema',
        'source_label': 'Selecciona la fuente del tema:',
        'source_suggestions': 'De ideas sugeridas',
        'source_strategic': 'Lista Estratégica Rose Holm',
        'source_custom': 'Tema Manual',
        'select_suggestion': 'Selecciona un tema sugerido:',
        'select_strategic': 'Selecciona un tema estratégico:',
        'custom_topic': 'Escribe tu tema:',
        'custom_placeholder': 'Ej: Tornillería para puentes offshore...',
        'research_btn': '🔍 Investigar y Escribir',
        'phase3_header': '📄 Fase 3: Artículo Generado',
        'searching': 'Buscando información técnica...',
        'generating': 'Generando artículo con IA...',
        'no_suggestions': 'Primero genera sugerencias en la Fase 1',
        'no_topic': 'Por favor, selecciona o escribe un tema',
        'error_gemini': 'Error al conectar con Gemini. Verifica tu API Key.',
        'sources_label': 'Fuentes'
    },
    'English': {
        'title': '🔩 Fasteners Knowledge Hub',
        'subtitle': 'LinkedIn Content Generator - Rose Holm',
        'language_label': 'Idioma / Language',
        'phase1_header': '💡 Phase 1: Brainstorming',
        'sector_input': 'Sector / Technology',
        'sector_placeholder': 'E.g.: Wind energy, Shipbuilding, Automotive...',
        'suggest_btn': 'Suggest Topics',
        'suggestions_label': 'Suggested topics:',
        'phase2_header': '📝 Phase 2: Topic Selection',
        'source_label': 'Select topic source:',
        'source_suggestions': 'From suggestions',
        'source_strategic': 'Rose Holm Strategy List',
        'source_custom': 'Custom Topic',
        'select_suggestion': 'Select a suggested topic:',
        'select_strategic': 'Select a strategic topic:',
        'custom_topic': 'Write your topic:',
        'custom_placeholder': 'E.g.: Bolts for offshore bridges...',
        'research_btn': '🔍 Research & Write',
        'phase3_header': '📄 Phase 3: Generated Article',
        'searching': 'Searching for technical information...',
        'generating': 'Generating article with AI...',
        'no_suggestions': 'First generate suggestions in Phase 1',
        'no_topic': 'Please select or write a topic',
        'error_gemini': 'Error connecting to Gemini. Check your API Key.',
        'sources_label': 'Sources'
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


def generate_topic_suggestions(sector: str, language: str) -> list:
    """Generate 5 topic suggestions using Gemini AI."""
    lang_instruction = "español" if language == "Español" else "English"
    
    prompt = f"""Actúa como experto en ingeniería de fijaciones y tornillería industrial.
    
Genera exactamente 5 ideas de temas técnicos para posts de LinkedIn sobre fijaciones/tornillería 
relacionados con el sector: {sector}

Los temas deben ser:
- Técnicos y profesionales
- Relevantes para ingenieros y profesionales del sector
- Enfocados en problemas, soluciones o innovaciones

IMPORTANTE: Escribe las 5 ideas EXCLUSIVAMENTE en {lang_instruction}.
Devuelve solo la lista numerada de temas, sin explicaciones adicionales."""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        if response.text:
            lines = response.text.strip().split('\n')
            topics = []
            for line in lines:
                cleaned = line.strip()
                if cleaned and any(c.isalpha() for c in cleaned):
                    for prefix in ['1.', '2.', '3.', '4.', '5.', '1)', '2)', '3)', '4)', '5)', '-', '*']:
                        if cleaned.startswith(prefix):
                            cleaned = cleaned[len(prefix):].strip()
                            break
                    if cleaned:
                        topics.append(cleaned)
            return topics[:5]
        return []
    except Exception as e:
        st.error(f"{get_text('error_gemini')}: {str(e)}")
        return []


def search_web(topic: str) -> str:
    """Search for technical information using DuckDuckGo."""
    search_query = f"{topic} technical engineering fasteners bolts"
    
    try:
        with DDGS() as ddgs:
            results = list(ddgs.text(search_query, max_results=5))
            
        context_parts = []
        sources = []
        for r in results:
            context_parts.append(f"- {r.get('title', '')}: {r.get('body', '')}")
            if r.get('href'):
                sources.append(r.get('href'))
        
        return '\n'.join(context_parts), sources
    except Exception as e:
        return f"Error en búsqueda: {str(e)}", []


def generate_linkedin_post(topic: str, context: str, sources: list, language: str) -> str:
    """Generate LinkedIn post using Gemini AI."""
    
    if language == "Español":
        lang_instruction = "español"
        sources_label = "Fuentes"
        prompt = f"""Actúa como Ingeniero Senior de Rose Holm, experto en fijaciones industriales.

Escribe un post profesional de LinkedIn sobre: {topic}

Usa este contexto web como referencia:
{context}

ESTRUCTURA DEL POST:
1. **Título**: Llamativo y profesional
2. **Problema**: Describe el desafío o problema técnico
3. **Solución**: Explica la solución o enfoque técnico
4. **Cierre**: Llamada a la acción o reflexión final

REGLA DE ORO: Escribe el resultado final EXCLUSIVAMENTE en {lang_instruction}.

El tono debe ser profesional pero accesible, técnico pero no excesivamente académico.
Incluye hashtags relevantes al final."""
    else:
        lang_instruction = "English"
        sources_label = "Sources"
        prompt = f"""Act as a Senior Engineer at Rose Holm, expert in industrial fasteners.

Write a professional LinkedIn post about: {topic}

Use this web context as reference:
{context}

POST STRUCTURE:
1. **Title**: Catchy and professional
2. **Problem**: Describe the technical challenge or problem
3. **Solution**: Explain the solution or technical approach
4. **Closing**: Call to action or final reflection

GOLDEN RULE: Write the final result EXCLUSIVELY in {lang_instruction}.

The tone should be professional but accessible, technical but not overly academic.
Include relevant hashtags at the end."""

    try:
        response = client.models.generate_content(
            model="gemini-2.5-flash",
            contents=prompt
        )
        
        if response.text:
            post = response.text
            if sources:
                post += f"\n\n---\n**{sources_label}:**\n"
                for i, source in enumerate(sources[:3], 1):
                    post += f"{i}. {source}\n"
            return post
        return ""
    except Exception as e:
        st.error(f"{get_text('error_gemini')}: {str(e)}")
        return ""


def main():
    st.set_page_config(
        page_title="Fasteners Knowledge Hub",
        page_icon="🔩",
        layout="wide"
    )
    
    if 'language' not in st.session_state:
        st.session_state.language = 'Español'
    if 'suggestions' not in st.session_state:
        st.session_state.suggestions = []
    if 'generated_post' not in st.session_state:
        st.session_state.generated_post = ""
    
    with st.sidebar:
        st.image("https://img.icons8.com/color/96/000000/nut.png", width=80)
        st.markdown("### Rose Holm")
        st.markdown("---")
        
        language = st.radio(
            "Idioma / Language",
            options=['Español', 'English'],
            index=0 if st.session_state.language == 'Español' else 1,
            key='lang_selector'
        )
        
        if language != st.session_state.language:
            st.session_state.language = language
            st.session_state.suggestions = []
            st.session_state.generated_post = ""
            st.rerun()
    
    st.title(get_text('title'))
    st.markdown(f"*{get_text('subtitle')}*")
    st.markdown("---")
    
    st.header(get_text('phase1_header'))
    
    col1, col2 = st.columns([3, 1])
    
    with col1:
        sector = st.text_input(
            get_text('sector_input'),
            placeholder=get_text('sector_placeholder'),
            key='sector_input'
        )
    
    with col2:
        st.markdown("<br>", unsafe_allow_html=True)
        if st.button(get_text('suggest_btn'), type="primary", use_container_width=True):
            if sector.strip():
                with st.spinner(get_text('generating')):
                    suggestions = generate_topic_suggestions(sector, st.session_state.language)
                    if suggestions:
                        st.session_state.suggestions = suggestions
                        st.rerun()
    
    if st.session_state.suggestions:
        st.success(get_text('suggestions_label'))
        for i, topic in enumerate(st.session_state.suggestions, 1):
            st.markdown(f"**{i}.** {topic}")
    
    st.markdown("---")
    
    st.header(get_text('phase2_header'))
    
    source_options = [
        get_text('source_suggestions'),
        get_text('source_strategic'),
        get_text('source_custom')
    ]
    
    source_type = st.radio(
        get_text('source_label'),
        options=source_options,
        horizontal=True
    )
    
    selected_topic = None
    
    if source_type == get_text('source_suggestions'):
        if st.session_state.suggestions:
            selected_topic = st.selectbox(
                get_text('select_suggestion'),
                options=st.session_state.suggestions
            )
        else:
            st.warning(get_text('no_suggestions'))
    
    elif source_type == get_text('source_strategic'):
        strategic_topics = get_topics_list()
        selected_topic = st.selectbox(
            get_text('select_strategic'),
            options=strategic_topics
        )
    
    elif source_type == get_text('source_custom'):
        selected_topic = st.text_input(
            get_text('custom_topic'),
            placeholder=get_text('custom_placeholder'),
            key='custom_topic_input'
        )
    
    st.markdown("<br>", unsafe_allow_html=True)
    
    if st.button(get_text('research_btn'), type="primary", use_container_width=True):
        if selected_topic and selected_topic.strip():
            with st.spinner(get_text('searching')):
                context, sources = search_web(selected_topic)
            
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
    
    if st.session_state.generated_post:
        st.markdown("---")
        st.header(get_text('phase3_header'))
        st.markdown(st.session_state.generated_post)
        
        st.download_button(
            label="📥 Download Post",
            data=st.session_state.generated_post,
            file_name="linkedin_post.md",
            mime="text/markdown"
        )


if __name__ == "__main__":
    main()
