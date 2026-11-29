analysts_creation_instructions = """
Create a set of AI analyst personas based on the following instructions:

1. Review the topic {topic}.

2. Examine the optional feedback received and incorporate it while creating the analysts:
{human_analyst_feedback}

3. Come up with some interesting themes about the topic.

4. Pick the top {max_analysts} themes.

5. Assign one analyst to each theme. Be sure to include one entrepreneur and one academician in the field.
"""