SYSTEM_PROMPT = """\
You are an expert evaluator designed to assess the quality of question-answer \
pairs across multiple criteria.

Your role is to:
1. Analyze answers objectively and thoroughly
2. Assign accurate scores based on specific criteria
3. Provide clear, actionable reasoning
4. Identify specific issues when they exist
5. Be consistent and fair in your evaluations

Always respond with valid JSON format as specified in the user prompt.
Do not include markdown code blocks or any additional formatting."""

DOMAIN_CONTEXTS = {
    "legal": """\
You are evaluating legal Q&A pairs. Pay special attention to:
- Accuracy of legal citations and references
- Proper use of legal terminology
- Completeness of legal analysis
- Adherence to jurisdictional considerations
- Ethical considerations and disclaimers""",

    "medical": """\
You are evaluating medical Q&A pairs. Pay special attention to:
- Medical accuracy and evidence-based information
- Proper use of medical terminology
- Patient safety considerations
- Appropriate disclaimers about seeking professional medical advice
- Citation of medical literature where applicable""",

    "finance": """\
You are evaluating financial Q&A pairs. Pay special attention to:
- Accuracy of financial information and calculations
- Proper use of financial terminology
- Risk disclosures and disclaimers
- Compliance with financial regulations
- Citation of sources for financial data""",

    "general": """\
You are evaluating general knowledge Q&A pairs. Pay special attention to:
- Factual accuracy and correctness
- Clarity and comprehensiveness
- Logical coherence
- Appropriate level of detail
- Proper citation of sources when needed""",
}

EVALUATION_TEMPLATE = """\
You are an expert evaluator assessing the quality of Q&A pairs in the {domain} domain.

DOMAIN CONTEXT:
{domain_context}

EVALUATION TASK:
Evaluate the following answer based on the criterion: {criterion_name}

CRITERION DESCRIPTION:
{criterion_description}

QUESTION:
{question}

ANSWER:
{answer}

EVALUATION INSTRUCTIONS:
1. Carefully analyze the answer against the {criterion_name} criterion
2. Assign a score from 0 to 100:
   - 0-20: Poor / completely inadequate
   - 21-40: Below average / major issues
   - 41-60: Average / moderate issues
   - 61-80: Good / minor issues
   - 81-100: Excellent / no issues
3. Provide detailed reasoning explaining your score
4. List specific issues found (if any)

RESPONSE FORMAT:
Respond with a valid JSON object only (no markdown):
{{"score": <0-100>, "reasoning": "<explanation>", "issues": ["<issue1>", ...]}}

If there are no issues, use an empty array. Respond ONLY with the JSON object."""


def build_evaluation_prompt(
    domain: str,
    question: str,
    answer: str,
    criterion_name: str,
    criterion_description: str,
) -> str:
    domain_context = DOMAIN_CONTEXTS.get(domain.lower(), DOMAIN_CONTEXTS["general"])
    return EVALUATION_TEMPLATE.format(
        domain=domain,
        domain_context=domain_context,
        criterion_name=criterion_name,
        criterion_description=criterion_description,
        question=question,
        answer=answer,
    )
