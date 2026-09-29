const express = require('express');
const natural = require('natural');
const app = express();
const port = 5000;

app.use(express.json());

app.get('/analyze/:text', (req, res) => {
    const rawText = req.params.text;
    
    // check if text exists
    if (!rawText) {
        // console.log("missing text param");
        return res.status(400).json({ error: "Text parameter is missing" });
    }
    
    // initialize natural language processor
    const Analyzer = natural.SentimentAnalyzer;
    const stemmer = natural.PorterStemmer;
    const analyzer = new Analyzer("English", stemmer, "afinn");
    
    // console.log("analyzing:", rawText);
    const score = analyzer.getSentiment(rawText.split(' '));

    let finalSentiment = "neutral";
    if (score > 0.3) {
        finalSentiment = "positive";
    } else if (score < -0.3) {
        finalSentiment = "negative";
    }

    res.json({ sentiment: finalSentiment });
});

app.listen(port, () => {
    console.log(`Sentiment Analyzer is running on http://localhost:${port}`);
});
