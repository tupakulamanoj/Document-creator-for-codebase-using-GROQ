

from crewai import Agent, Task, Crew
from crewai_tools import PDFSearchTool, DOCXSearchTool, TXTSearchTool, CSVSearchTool
from crewai.tools import BaseTool
from typing import Optional, List
import os
import dotenv

# Load environment variables
dotenv.load_dotenv()
os.environ['OPENAI_API_KEY'] = os.getenv('OPENAI_API_KEY')


class SimplePDFSearchTool(BaseTool):
    name: str = "PDF Search Tool"
    description: str = "Searches a PDF with simple text queries"
    pdf_path: Optional[str] = None
    
    def __init__(self, pdf_path: str = None, **kwargs):
        super().__init__(**kwargs)
        self.pdf_path = pdf_path
        self._original_tool = PDFSearchTool(pdf=self.pdf_path)
    
    def _run(self, query: str) -> str:
        if isinstance(query, dict):
            query = query.get('description', '')
        return self._original_tool._run(str(query))


class SimpleDOCXSearchTool(BaseTool):
    name: str = "DOCX Search Tool"
    description: str = "Searches a DOCX with simple text queries"
    doc_path: Optional[str] = None
    
    def __init__(self, doc_path: str = None, **kwargs):
        super().__init__(**kwargs)
        self.doc_path = doc_path
        self._original_tool = DOCXSearchTool(doc=self.doc_path)
    
    def _run(self, query: str) -> str:
        if isinstance(query, dict):
            query = query.get('description', '')
        return self._original_tool._run(str(query))


class SimpleTXTSearchTool(BaseTool):
    name: str = "text Search Tool"
    description: str = "Searches a txt file with simple text queries"
    txt_path: Optional[str] = None
    
    def __init__(self, txt_path: str = None, **kwargs):
        super().__init__(**kwargs)
        self.txt_path = txt_path
        self._original_tool = TXTSearchTool(txt=self.txt_path)
    
    def _run(self, query: str) -> str:
        if isinstance(query, dict):
            query = query.get('description', '')
        return self._original_tool._run(str(query))


class SimpleCSVSearchTool(BaseTool):
    name: str = "CSV Search Tool"
    description: str = "Searches a csv file with simple text queries"
    csv_path: Optional[str] = None
    
    def __init__(self, csv_path: str = None, **kwargs):
        super().__init__(**kwargs)
        self.csv_path = csv_path
        self._original_tool = CSVSearchTool(csv=self.csv_path)
    
    def _run(self, query: str) -> str:
        if isinstance(query, dict):
            query = query.get('description', '')
        return self._original_tool._run(str(query))
def crew_setup(files_path: List[str], audience_type: str = "external"):
    """
    Initialize the crew with multiple file support and audience type consideration
    
    Args:
        files_path: List of paths to the files (supports .pdf, .docx, .txt, .csv)
        audience_type: Either "internal" or "external" to control content inclusion
    """
    # Validate inputs
    if not files_path:
        raise ValueError("files_path cannot be empty")
    
    if audience_type not in ["internal", "external"]:
        raise ValueError("audience_type must be either 'internal' or 'external'")
    
    # Validate file existence
    for path in files_path:
        if not os.path.exists(path):
            raise FileNotFoundError(f"File not found: {path}")
    
    tools = []
    file_info = []  # Track file information for better agent naming
    
    # Initialize tools for each file
    for path in files_path:
        ext = os.path.splitext(path)[1].lower()
        filename = os.path.basename(path)
        
        if ext == ".pdf":
            tools.append(SimplePDFSearchTool(pdf_path=path))
            file_info.append({"type": "PDF", "name": filename, "path": path})
        elif ext == ".docx":
            tools.append(SimpleDOCXSearchTool(doc_path=path))
            file_info.append({"type": "DOCX", "name": filename, "path": path})
        elif ext == ".txt":
            tools.append(SimpleTXTSearchTool(txt_path=path))
            file_info.append({"type": "TXT", "name": filename, "path": path})
        elif ext == ".csv":
            tools.append(SimpleCSVSearchTool(csv_path=path))
            file_info.append({"type": "CSV", "name": filename, "path": path})
        else:
            print(f"Warning: Unsupported file type {ext} for file {filename}")
            continue
    
    if not tools:
        raise ValueError("No supported files found in the provided paths")
    
    print(f"Processing {len(tools)} files: {[info['name'] for info in file_info]}")
    
    # Create search agents and tasks for each file
    search_agents = []
    search_tasks = []

    for idx, (tool, info) in enumerate(zip(tools, file_info)):
        agent = Agent(
            role=f"{info['type']} Analysis Agent",
            goal=f"Extract comprehensive insights from {info['name']} ({info['type']} file)",
            backstory=f"""You are a specialized document analyst with expertise in {info['type']} files. 
            You excel at identifying key information, structure, and content themes that are relevant 
            for presentation development. You focus on extracting actionable insights that can be 
            transformed into compelling presentation content.""",
            tools=[tool],
            verbose=False
        )
        search_agents.append(agent)

        task = Task(
            description=f"""
            Analyze the {info['type']} file '{info['name']}' and extract comprehensive insights including:
            
            1. Document structure and main sections
            2. Key themes and topics
            3. Important data points, statistics, or findings
            4. Client information, challenges, or requirements (if applicable)
            5. Solutions, recommendations, or proposals (if applicable)
            6. Any pricing, timeline, or resource information
            7. Team information or case studies
            
            Search for various content types using queries like:
            - "executive summary introduction overview"
            - "client challenge problem issue"
            - "solution approach methodology"
            - "pricing cost budget investment"
            - "timeline schedule milestones"
            - "team experience qualifications"
            - "case study example results"
            - "benefits value proposition"
            
            Provide a structured summary that identifies the document's purpose and key content areas.
            """,
            expected_output=f"""
            A detailed summary of {info['name']} containing:
            - Document type and purpose
            - Main sections identified
            - Key insights and data points
            - Relevant content for presentation development
            - Any sensitive/internal information flagged
            """,
            agent=agent
        )
        search_tasks.append(task)

    # Enhanced Collector Agent
    collector_agent = Agent(
        role="Multi-Document Integration Specialist",
        goal="Synthesize insights from multiple documents to create a unified, comprehensive context for presentation development",
        backstory="""You are an expert at analyzing and synthesizing information from multiple sources. 
        You excel at identifying common themes, complementary information, and potential conflicts 
        between different documents. You create coherent narratives from diverse sources while 
        maintaining the integrity of each source's unique contributions.""",
        verbose=False
    )

    # Enhanced Collector Task
    collector_task = Task(
        description=f"""
        Analyze and synthesize the insights from all {len(search_tasks)} document analysis agents to create 
        a comprehensive, unified context. Your synthesis should:
        
        1. Identify common themes and topics across all documents
        2. Organize information into logical presentation categories
        3. Highlight complementary information from different sources
        4. Flag any conflicts or inconsistencies between documents
        5. Prioritize information based on relevance for presentation development
        6. Maintain source attribution for key insights
        
        Create a master outline that shows how information from different files can be 
        combined into a cohesive presentation narrative.
        """,
        expected_output="""
        A comprehensive synthesis report containing:
        - Master outline of presentation topics
        - Key insights organized by theme/section
        - Source attribution for major points
        - Identified synergies between documents
        - Flagged inconsistencies or conflicts
        - Prioritized content for presentation development
        """,
        agent=collector_agent,
        context=search_tasks
    )

    # Enhanced Proposal Analyst with multi-file awareness
    Proposal_Analyst = Agent(
        role="Multi-Document Proposal Analyst",
        goal=f"""
        Analyze the synthesized content from multiple documents to create a structured presentation outline,
        while {'including' if audience_type == 'internal' else 'excluding'} sensitive/internal information 
        based on the intended audience.
        """,
        backstory="""
        You are an experienced consultant who specializes in synthesizing information from multiple 
        sources into coherent, compelling narratives. You understand how to weave together insights 
        from various documents while maintaining logical flow and avoiding redundancy. You excel 
        at identifying the most impactful content for presentations.
        """,
        allow_delegation=False,
        verbose=False
    )

    Proposal_Analyst_task = Task(
        description = f"""
        Analyze the synthesized insights from multiple documents and create a persuasive presentation outline.

        Focus on:
        1. Structuring key content into sections aligned with persuasive business narratives
        2. Merging insights across sources without duplication
        3. Identifying the most impactful content for communication
        4. Ensuring each section has 5 key points for balanced slide content

        Recommended sections (each with exactly 5 key points):
        - Executive Summary (5 key takeaways)
        - Client Challenges (5 main challenges)
        - Proposed Solution (5 solution components)
        - Implementation Plan (5 implementation phases)
        - Case Studies (5 case study highlights)
        - Team Credentials (5 key qualifications)
        - Pricing & ROI (5 financial highlights)
        - Timeline & Next Steps (5 milestones/actions)

        Audience-specific handling:
        {'''
        - Internal:
        - Include all content, including sensitive/internal details
        - Highlight strategic logic, financials, and internal discussion
        ''' if audience_type == "internal" else '''
        - External:
        - Exclude or flag sensitive/internal information
        - Prioritize content clarity, value, and client-facing professionalism
        '''}

        Output format:
        Structured JSON with:
        - section_title
        - 5 key points (exactly)
        - source_attribution
        - Optional flag: "internal_only"
        """
        ,
        expected_output=f"""
        A structured JSON object with presentation sections as keys and exactly 5 key points per section.
        Each section should combine relevant information from multiple source documents where applicable.
        Include source attribution for major points.
        {
            'All sections included regardless of sensitivity.' if audience_type == 'internal' 
            else 'Include "internal_sections" key listing excluded sensitive sections.'
        }
        """,
        context=[collector_task],
        agent=Proposal_Analyst
    )

    # Enhanced Presentation Architect with 5-point focus
    Presentation_Architect = Agent(
        role="Multi-Source Presentation Architect",
        goal=f"""
        Transform synthesized content from multiple documents into concise, impactful slides 
        with exactly 5 points per slide for {audience_type} audience.
        """,
        backstory="""
        You are a presentation expert who specializes in creating compelling slides from complex, 
        multi-source content. You know how to distill information from various documents into 
        clear, concise messages while maintaining the richness of the original insights.
        """,
        tools=[],
        allow_delegation=False,
        verbose=False
    )

    Presentation_Architect_task = Task(
        description=f"""
            Convert the structured proposal content into a high-impact sales presentation slide deck.

            Your responsibilities:
            1. Map proposal sections directly to slide titles (e.g., "Client Challenges" → slide titled "Client Challenges")
            2. Create exactly 5 bullet points per slide (12-15 words each) for optimal impact and clarity
            3. Ensure each bullet point is a complete thought that stands alone
            4. Follow persuasive business flow: Problem → Solution → Proof → ROI → Action

            Strict requirements:
            - Every slide must have exactly 5 bullet points
            - Each bullet point should be 12-15 words
            - Maintain parallel structure across bullet points
            - Use action-oriented language

            Audience-specific handling:
            {'''
            - Internal:
            - Use complete proposal content, even if technical
            - Include internal examples, pricing, and strategy
            ''' if audience_type == "internal" else '''
            - External:
            - Exclude or sanitize any internal-only content
            - Focus on client benefits and value propositions
            '''}

            Output format:
            [
            {{
                "title": "Slide Title",
                "bullets": [
                    "First point (12-15 words)",
                    "Second point (12-15 words)",
                    "Third point (12-15 words)",
                    "Fourth point (12-15 words)",
                    "Fifth point (12-15 words)"
                ],
                "sources": ["file1.pdf", "file2.docx"]
            }}
            ]
            """,
        expected_output="""
        A JSON array of slide objects, each containing:
        - title: Clear, compelling slide title
        - bullets: Array of exactly 5 concise bullet points (12-15 words each)
        - sources: Brief note on which documents contributed to this slide
        """,
        context=[collector_task, Proposal_Analyst_task],
        agent=Presentation_Architect
    )

    Visual_Design_Consultant = Agent(
        role="Creative Director",
        goal="Enhance slides with appropriate visual suggestions that work across multi-source content",
        backstory="""You specialize in creating cohesive visual narratives that work well with 
        content synthesized from multiple sources.""",
        tools=[],
        allow_delegation=False,
        verbose=False
    )

    Visual_Design_Consultant_task = Task(
        description=f"""
        Add compelling visual suggestions to each slide to support persuasive communication.

        Visuals should:
        - Enhance clarity and engagement
        - Match content purpose (e.g., problem → pain chart, ROI → bar graph)
        - Stay professional and brand-consistent
        - Support the 5-point structure of each slide

        For each slide's 5 bullet points, suggest:
        1. One main visual that represents the core concept
        2. Supporting visuals/icons for each of the 5 points
        3. Data visualization where applicable

        Audience-specific handling:
        {'''
        - Internal:
        - Include detailed charts and technical diagrams
        - Suggest visuals with deeper operational insight
        ''' if audience_type == "internal" else '''
        - External:
        - Keep visuals high-level and client-safe
        - Focus on benefits and outcomes
        '''}

        Output format:
        Enhanced slide objects with:
        - visual_suggestions: [
            "Main visual: [description]",
            "Point 1: [icon/visual]",
            "Point 2: [icon/visual]",
            "Point 3: [icon/visual]",
            "Point 4: [icon/visual]",
            "Point 5: [icon/visual]"
          ]
        """,
        expected_output="""
        Enhanced JSON array with visual_suggestions added to each slide object.
        Each slide should have one main visual suggestion and 5 supporting visual suggestions.
        """,
        context=[collector_task, Proposal_Analyst_task, Presentation_Architect_task],
        agent=Visual_Design_Consultant
    )

    Presentation_Speechwriter = Agent(
        role="Executive Sales Coach",
        goal="Create compelling speaker notes that leverage insights from all source documents",
        backstory="""You excel at creating speaker notes that weave together insights from 
        multiple sources into compelling, coherent narratives.""",
        tools=tools,  # Access to all file search tools
        allow_delegation=False,
        verbose=False
    )

    Presentation_Speechwriter_task = Task(
        description=f"""
            Write persuasive speaker notes for each slide to support effective client communication.

            For each of the 5 bullet points on every slide:
            1. Provide 1-2 sentences expanding on the point
            2. Reference supporting data or examples from source files
            3. Include transition phrases to next point/slide
            4. Highlight differentiators and benefits

            Structure for each slide:
            - Opening statement introducing the slide
            - 5 talking points (one for each bullet)
            - Closing transition to next slide

            Audience-specific handling:
            {'''
            - Internal:
            - Include detailed internal logic and numbers
            - Reference internal insights as needed
            ''' if audience_type == "internal" else '''
            - External:
            - Omit internal-only content
            - Focus on client benefits
            '''}

            Output format:
            Enhanced slide objects with:
            - speaker_notes: {{
                "introduction": "...",
                "point1": "...",
                "point2": "...",
                "point3": "...",
                "point4": "...",
                "point5": "...",
                "transition": "..."
            }},
            - (retain title, bullets, sources from previous task)
            """,
        expected_output="""
        Enhanced JSON array with detailed speaker notes added to each slide object.
        Each slide's notes should cover all 5 bullet points with supporting references.
        """,
        context=[collector_task, Proposal_Analyst_task, Presentation_Architect_task],
        agent=Presentation_Speechwriter
    )

    Deck_Compiler = Agent(
        role="Multi-Source Production Specialist",
        goal="Compile all components into a final presentation that effectively represents all source materials",
        backstory="""You ensure final deliverables properly represent the synthesis of multiple 
        source documents in a clean, professional format.""",
        tools=[],
        allow_delegation=False,
        verbose=False
    )

    Deck_Compiler_task = Task(
        description=f"""
            Compile a complete presentation deck, combining structured content, visuals, and speaker notes.

            Requirements:
            1. Verify each slide has exactly 5 bullet points
            2. Ensure visual suggestions support all 5 points
            3. Check speaker notes cover all 5 points
            4. Maintain consistent structure throughout
            5. Include metadata for traceability

            Final output should be ready for import into presentation software.

            Audience-specific handling:
            {'''
            - Internal:
            - Include all content, visuals, and internal insights
            - Retain all metadata and original structure
            ''' if audience_type == "internal" else '''
            - External:
            - Exclude or redact flagged internal content
            - Ensure polished, client-facing presentation
            '''}
            """,
        expected_output=f"""
        A complete JSON presentation structure with:
        - Title slide with presentation title
        - Agenda slide listing all sections
        - Content slides (each with exactly 5 bullet points)
        - Visual suggestions for each slide
        - Detailed speaker notes for each slide
        - Source attribution
        - Audience-appropriate content filtering
        
        Format:
        {{
            "presentation_title": "...",
            "slides": [
                {{
                    "title": "...",
                    "type": "title/agenda/content",
                    "bullets": ["...", "...", "...", "...", "..."],
                    "visual_suggestions": ["..."],
                    "speaker_notes": {{...}},
                    "sources": ["..."]
                }},
                ...
            ],
            "metadata": {{
                "audience_type": "{audience_type}",
                "source_files": {[info['name'] for info in file_info]},
                "generated_date": "..."
            }}
        }}
        """,
        context=[collector_task, Proposal_Analyst_task, Presentation_Architect_task, 
                Visual_Design_Consultant_task, Presentation_Speechwriter_task],
        agent=Deck_Compiler
    )

    # Create the crew
    try:
        crew = Crew(
            agents=search_agents + [
                collector_agent,
                Proposal_Analyst,
                Presentation_Architect,
                Visual_Design_Consultant,
                Presentation_Speechwriter,
                Deck_Compiler
            ],
            tasks=search_tasks + [
                collector_task,
                Proposal_Analyst_task,
                Presentation_Architect_task,
                Visual_Design_Consultant_task,
                Presentation_Speechwriter_task,
                Deck_Compiler_task
            ],
            process="sequential"
        )
    except Exception as e:
        print(f"Error creating crew: {e}")
        # Fallback without verbose parameter
        crew = Crew(
            agents=search_agents + [
                collector_agent,
                Proposal_Analyst,
                Presentation_Architect,
                Visual_Design_Consultant,
                Presentation_Speechwriter,
                Deck_Compiler
            ],
            tasks=search_tasks + [
                collector_task,
                Proposal_Analyst_task,
                Presentation_Architect_task,
                Visual_Design_Consultant_task,
                Presentation_Speechwriter_task,
                Deck_Compiler_task
            ],
            process="sequential",
            verbose=False
        )
    
    return crew