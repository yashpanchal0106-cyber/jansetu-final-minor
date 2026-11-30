
const express = require('express');
const http = require('http');
const path = require('path');
const { Server } = require('socket.io');
const cors = require('cors');

const app = express();
const server = http.createServer(app);

app.use(cors());
app.use(express.json());
app.use(express.static(__dirname));

// Route handlers for distinct citizen and admin routes
app.get('/citizen', (req, res) => {
  res.sendFile(path.join(__dirname, 'index.html'));
});

app.get('/admin', (req, res) => {
  res.sendFile(path.join(__dirname, 'admin.html'));
});

app.get('/', (req, res) => {
  res.sendFile(path.join(__dirname, 'index.html'));
});

const io = new Server(server, {
  cors: { origin: "*" }
});

let complaintsDb = [
  { id: "CPG/MP/2026/1081", loc: "Vijay Nagar", issue: "Faulty transformer causing blackout", urgency: "High", dept: "Electricity Board", status: "Pending Dispatch", lat: 22.7533, lng: 75.8937 },
  { id: "CPG/MP/2026/1082", loc: "Freeganj", issue: "Water contamination in municipal line", urgency: "High", dept: "Water & Sanitation", status: "Pending Dispatch", lat: 23.1765, lng: 75.7885 },
  { id: "CPG/MP/2026/1083", loc: "Tower Chowk", issue: "Broken street light near crossing", urgency: "Medium", dept: "Public Lighting", status: "Pending Dispatch", lat: 23.1730, lng: 75.7920 }
];

app.get('/api/tickets', (req, res) => {
  res.json({ success: true, data: complaintsDb });
});

app.post('/api/tickets', (req, res) => {
  const newTicket = req.body;
  complaintsDb.unshift(newTicket);
  io.emit('NEW_COMPLAINT', newTicket);
  res.status(201).json({ success: true, data: newTicket });
});

app.post('/api/dispatch', (req, res) => {
  const dispatchData = req.body;
  const ticket = complaintsDb.find(t => t.id === dispatchData.id);
  if (ticket) ticket.status = "Dispatched & Resolved";
  io.emit('VEHICLE_DISPATCHED', dispatchData);
  res.json({ success: true, data: dispatchData });
});

io.on('connection', (socket) => {
  socket.emit('INIT_TICKETS', complaintsDb);

  socket.on('NEW_COMPLAINT', (ticket) => {
    complaintsDb.unshift(ticket);
    io.emit('NEW_COMPLAINT', ticket);
  });

  socket.on('VEHICLE_DISPATCHED', (payload) => {
    const ticket = complaintsDb.find(t => t.id === payload.id);
    if (ticket) ticket.status = "Dispatched & Resolved";
    io.emit('VEHICLE_DISPATCHED', payload);
  });
});

const PORT = 3000;
server.listen(PORT, '0.0.0.0', () => {
  console.log(`JanSetu Central Backend running on port ${PORT}`);
});