This search engine crawls wikipedia starting from the "cognitive science" page in breadth-first style for up to 50 pages 
It features: an independent crawler, a whoosh full-text index and a flask web interface 

## For the search algorithm to work you have to 
1. Run "pip install -r requirements.txt" to install all requirements
2. Execute "python crawler.py", crawls pages and creates the search index ("indexdir")
3. Open the website by running "python frontend.py" and clicking on the link shown in your terminal


## Our Extras
Search engine: 
    - Fuzzy search to tolerate typos (e.g. "lingustics" instead of "linguistics")
    - Word stemming to match word variations like singular/plural or verb tenses (e.g. searching "think" can give results with "thinking" )
    - Highlighted text teasers showing matching snippets directly under each result
UI: 
    - Pre-filled search bar on result page allows to directly ask follow up searches and allows little changes to be easily made
    - Custom domain-themed image on the start page