const express = require('express');
const natural = require('natural');
const app = express();
const port = 5000;

app.use(express.json());

app.get('/analyze/:text', (req, res) => {
    const text = req.params.text;
    if (!text) {
        return res.status(400).json({ error: "Text parameter is missing" });
    }
    const Analyzer = natural.SentimentAnalyzer;
    const stemmer = natural.PorterStemmer;
    const analyzer = new Analyzer("English", stemmer, "afinn");
    const sentimentValue = analyzer.getSentiment(text.split(' '));

    let sentiment = "neutral";
    if (sentimentValue > 0.3) {
        sentiment = "positive";
    } else if (sentimentValue < -0.3) {
        sentiment = "negative";
    }

    res.json({ sentiment: sentiment });
});

app.listen(port, () => {
    console.log(`Sentiment Analyzer is running on http://localhost:${port}`);
});
