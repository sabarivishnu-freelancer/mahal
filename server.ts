import express from "express";
import { createServer as createViteServer } from "vite";
import Database from "better-sqlite3";
import path from "path";
import { fileURLToPath } from "url";
import dotenv from "dotenv";

dotenv.config();

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

const db = new Database("ophthalmic.db");

// Initialize Database
db.exec(`
  CREATE TABLE IF NOT EXISTS doctors (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT UNIQUE,
    password TEXT
  );

  CREATE TABLE IF NOT EXISTS patients (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    name TEXT,
    age INTEGER,
    gender TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP
  );

  CREATE TABLE IF NOT EXISTS diagnoses (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id INTEGER,
    severity TEXT,
    confidence REAL,
    image_url TEXT,
    heatmap_url TEXT,
    notes TEXT,
    created_at DATETIME DEFAULT CURRENT_TIMESTAMP,
    FOREIGN KEY(patient_id) REFERENCES patients(id)
  );
`);

// Seed a default doctor if none exists
const doctorExists = db.prepare("SELECT * FROM doctors WHERE username = ?").get("admin");
if (!doctorExists) {
  db.prepare("INSERT INTO doctors (username, password) VALUES (?, ?)").run("admin", "admin123");
  
  // Seed some patients
  const p1 = db.prepare("INSERT INTO patients (name, age, gender) VALUES (?, ?, ?)").run("John Smith", 62, "Male");
  const p2 = db.prepare("INSERT INTO patients (name, age, gender) VALUES (?, ?, ?)").run("Maria Garcia", 54, "Female");
  const p3 = db.prepare("INSERT INTO patients (name, age, gender) VALUES (?, ?, ?)").run("Robert Chen", 71, "Male");

  // Seed some diagnoses
  db.prepare(`
    INSERT INTO diagnoses (patient_id, severity, confidence, image_url, heatmap_url, notes) 
    VALUES (?, ?, ?, ?, ?, ?)
  `).run(p1.lastInsertRowid, "Severe Macular Edema", 0.98, "https://picsum.photos/seed/eye1/400/300", "https://picsum.photos/seed/eye1/400/300", "Significant fluid accumulation observed in the sub-retinal space. Immediate intervention required.");
  
  db.prepare(`
    INSERT INTO diagnoses (patient_id, severity, confidence, image_url, heatmap_url, notes) 
    VALUES (?, ?, ?, ?, ?, ?)
  `).run(p2.lastInsertRowid, "Normal", 0.99, "https://picsum.photos/seed/eye2/400/300", "https://picsum.photos/seed/eye2/400/300", "Retinal layers appear healthy. No signs of edema.");
  
  db.prepare(`
    INSERT INTO diagnoses (patient_id, severity, confidence, image_url, heatmap_url, notes) 
    VALUES (?, ?, ?, ?, ?, ?)
  `).run(p3.lastInsertRowid, "Mild Macular Edema", 0.85, "https://picsum.photos/seed/eye3/400/300", "https://picsum.photos/seed/eye3/400/300", "Early signs of thickening detected. Recommend follow-up in 3 months.");
}

async function startServer() {
  const app = express();
  const PORT = 3000;

  app.use(express.json({ limit: '10mb' }));

  // API Routes
  app.post("/api/login", (req, res) => {
    const { username, password } = req.body;
    const doctor = db.prepare("SELECT * FROM doctors WHERE username = ? AND password = ?").get(username, password);
    if (doctor) {
      res.json({ success: true, user: { username: doctor.username } });
    } else {
      res.status(401).json({ success: false, message: "Invalid credentials" });
    }
  });

  app.get("/api/patients", (req, res) => {
    const patients = db.prepare("SELECT * FROM patients ORDER BY created_at DESC").all();
    res.json(patients);
  });

  app.post("/api/patients", (req, res) => {
    const { name, age, gender } = req.body;
    const result = db.prepare("INSERT INTO patients (name, age, gender) VALUES (?, ?, ?)").run(name, age, gender);
    res.json({ id: result.lastInsertRowid });
  });

  app.get("/api/diagnoses", (req, res) => {
    const diagnoses = db.prepare(`
      SELECT d.*, p.name as patient_name 
      FROM diagnoses d 
      JOIN patients p ON d.patient_id = p.id 
      ORDER BY d.created_at DESC
    `).all();
    res.json(diagnoses);
  });

  app.post("/api/diagnoses", (req, res) => {
    const { patient_id, severity, confidence, image_url, heatmap_url, notes } = req.body;
    const result = db.prepare(`
      INSERT INTO diagnoses (patient_id, severity, confidence, image_url, heatmap_url, notes) 
      VALUES (?, ?, ?, ?, ?, ?)
    `).run(patient_id, severity, confidence, image_url, heatmap_url, notes);
    res.json({ id: result.lastInsertRowid });
  });

  app.get("/api/stats", (req, res) => {
    const totalPatients = db.prepare("SELECT COUNT(*) as count FROM patients").get().count;
    const totalDiagnoses = db.prepare("SELECT COUNT(*) as count FROM diagnoses").get().count;
    const severityDist = db.prepare("SELECT severity, COUNT(*) as count FROM diagnoses GROUP BY severity").all();
    
    res.json({
      totalPatients,
      totalDiagnoses,
      severityDist
    });
  });

  // AI Analysis endpoint - calls Python Flask API
  app.post("/api/analyze", async (req, res) => {
    const { image, patient_id } = req.body;
    
    if (!image) {
      return res.status(400).json({ error: "No image provided" });
    }

    try {
      // Call Python AI API
      const response = await fetch("http://localhost:5000/api/predict", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ image }),
      });

      if (!response.ok) {
        throw new Error(`AI API error: ${response.statusText}`);
      }

      const prediction = await response.json();

      // Save diagnosis to database
      if (patient_id) {
        db.prepare(`
          INSERT INTO diagnoses (patient_id, severity, confidence, image_url, heatmap_url, notes) 
          VALUES (?, ?, ?, ?, ?, ?)
        `).run(
          patient_id,
          prediction.severity,
          prediction.confidence,
          image,
          image, // In production, this would be Grad-CAM output
          prediction.analysis
        );
      }

      return res.json(prediction);
    } catch (error) {
      console.error("Analysis error:", error);
      return res.status(500).json({ 
        error: "Analysis failed",
        message: String(error)
      });
    }
  });

  // Health check for AI API
  app.get("/api/ai-health", async (req, res) => {
    try {
      const response = await fetch("http://localhost:5000/api/health");
      const data = await response.json();
      res.json(data);
    } catch (error) {
      res.json({ 
        status: "disconnected",
        message: "AI API unavailable. Make sure Flask server is running on port 5000"
      });
    }
  });

  // Vite middleware for development
  if (process.env.NODE_ENV !== "production") {
    const vite = await createViteServer({
      server: { middlewareMode: true },
      appType: "spa",
    });
    app.use(vite.middlewares);
  } else {
    app.use(express.static(path.join(__dirname, "dist")));
    app.get("*", (req, res) => {
      res.sendFile(path.join(__dirname, "dist", "index.html"));
    });
  }

  app.listen(PORT, "0.0.0.0", () => {
    console.log(`Server running on http://localhost:${PORT}`);
  });
}

startServer();
