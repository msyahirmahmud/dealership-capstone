/*jshint esversion: 8 */
const express = require('express');
const mongoose = require('mongoose');
const cors = require('cors');
const Dealership = require('./database/dealership');
const Review = require('./database/review');

const app = express();
const port = 3030;

app.use(cors());
app.use(express.json());

// connect to the db, fallback to local if env is missing
mongoose.connect(process.env.MONGO_URL || 'mongodb://127.0.0.1:27017/dealershipsDB')
    .then(() => console.log('MongoDB connected successfully!'))
    .catch(err => console.log("DB connection error:", err));

app.get('/fetchDealers', async (req, res) => {
    // console.log("someone hit the fetchDealers endpoint");
    try {
        const allDealers = await Dealership.find();
        res.status(200).json(allDealers);
    } catch (error) {
        console.error(error);
        res.status(500).json({ error: 'Error fetching dealers' });
    }
});

app.get('/fetchDealer/:id', async (req, res) => {
    try {
        const dealerId = parseInt(req.params.id);
        // find one by ID
        const singleDealer = await Dealership.findOne({ id: dealerId });
        res.status(200).json([singleDealer]);
    } catch (error) {
        res.status(500).json({ error: 'Error fetching dealer details' });
    }
});

app.get('/fetchReviews', async (req, res) => {
    try {
        const allReviews = await Review.find();
        res.status(200).json(allReviews);
    } catch (error) {
        res.status(500).json({ error: 'Error fetching reviews' });
    }
});

app.get('/fetchReview/dealer/:id', async (req, res) => {
    try {
        const targetId = parseInt(req.params.id);
        console.log("fetching reviews for dealer", targetId);
        const reviewsFound = await Review.find({ dealership: targetId });
        res.status(200).json(reviewsFound);
    } catch (error) {
        res.status(500).json({ error: 'Error fetching reviews' });
    }
});

app.post('/insertReview', async (req, res) => {
    let rawData = req.body;
    // ensure it's a parsed object (handle case if raw text is sent accidentally)
    if (typeof rawData === 'string' || Buffer.isBuffer(rawData)) {
        rawData = JSON.parse(rawData.toString());
    }

    // get the highest id to increment
    const docs = await Review.find().sort( { id: -1 } );
    let nextId = docs.length > 0 ? docs[0].id + 1 : 1;
    
    const newReview = new Review({
        id: nextId,
        name: rawData.name,
        dealership: rawData.dealership,
        review: rawData.review,
        purchase: rawData.purchase,
        purchase_date: rawData.purchase_date,
        car_make: rawData.car_make,
        car_model: rawData.car_model,
        car_year: rawData.car_year,
    });
    
    try {
        const saved = await newReview.save();
        console.log("review saved successfully!");
        res.json(saved);
    } catch (error) {
        console.log("could not save review", error);
        res.status(500).json({ error: 'Error inserting review' });
    }
});

app.listen(port, () => {
    console.log(`Server is running on http://localhost:${port}`);
});
