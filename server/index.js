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

mongoose.connect(process.env.MONGO_URL || 'mongodb://127.0.0.1:27017/dealershipsDB', { useNewUrlParser: true, useUnifiedTopology: true })
    .then(() => console.log('MongoDB connected'))
    .catch(err => console.log(err));

app.get('/fetchDealers', async (req, res) => {
    try {
        const dealers = await Dealership.find();
        res.status(200).json(dealers);
    } catch (error) {
        res.status(500).json({ error: 'Error fetching dealers' });
    }
});

app.get('/fetchDealer/:id', async (req, res) => {
    try {
        const id = parseInt(req.params.id);
        const dealer = await Dealership.findOne({ id: id });
        res.status(200).json([dealer]);
    } catch (error) {
        res.status(500).json({ error: 'Error fetching dealer' });
    }
});

app.get('/fetchReviews', async (req, res) => {
    try {
        const reviews = await Review.find();
        res.status(200).json(reviews);
    } catch (error) {
        res.status(500).json({ error: 'Error fetching reviews' });
    }
});

app.get('/fetchReview/dealer/:id', async (req, res) => {
    try {
        const id = parseInt(req.params.id);
        const reviews = await Review.find({ dealership: id });
        res.status(200).json(reviews);
    } catch (error) {
        res.status(500).json({ error: 'Error fetching reviews' });
    }
});

app.post('/insertReview', express.raw({ type: '*/*' }), async (req, res) => {
    const data = JSON.parse(req.body);
    const documents = await Review.find().sort( { id: -1 } );
    let new_id = documents.length > 0 ? documents[0].id + 1 : 1;
    
    const review = new Review({
        id: new_id,
        name: data.name,
        dealership: data.dealership,
        review: data.review,
        purchase: data.purchase,
        purchase_date: data.purchase_date,
        car_make: data.car_make,
        car_model: data.car_model,
        car_year: data.car_year,
    });
    
    try {
        const savedReview = await review.save();
        res.json(savedReview);
    } catch (error) {
        console.log(error);
        res.status(500).json({ error: 'Error inserting review' });
    }
});

app.listen(port, () => {
    console.log(`Server is running on http://localhost:${port}`);
});
