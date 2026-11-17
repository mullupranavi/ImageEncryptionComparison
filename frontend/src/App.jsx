
import { useState } from "react";
import axios from "axios";
import {
  BarChart, Bar, XAxis, YAxis, Tooltip, Legend,
  ResponsiveContainer, CartesianGrid, LineChart, Line
} from "recharts";
import "./App.css";

const API = "https://imageencryptioncomparison.onrender.com";
function App() {
  const [file, setFile] = useState(null);
  const [preview, setPreview] = useState(null);
  const [result, setResult] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState("");

  const handleFile = (e) => {
    const selected = e.target.files?.[0];
    if (!selected) return;

    if (preview) URL.revokeObjectURL(preview);

    setFile(selected);
    setPreview(URL.createObjectURL(selected));
    setResult(null);
    setError("");
  };

  const compare = async () => {
    if (!file) {
      setError("Please select an image before starting the comparison.");
      return;
    }

    setLoading(true);
    setError("");
    setResult(null);

    try {
      const data = new FormData();
      data.append("file", file);

      const response = await axios.post(`${API}/compare`, data);
      setResult(response.data);
    } catch (err) {
      console.error(err);
      setError(
        err.response?.data?.detail ||
        "Unable to connect to the API. Check that your backend is running."
      );
    } finally {
      setLoading(false);
    }
  };

  const aes = result?.aes_gcm || {};
  const chacha = result?.chacha20_poly1305 || {};
  const ml = result?.ml_evaluation || {};
  const recommendation = result?.recommendation || {};

  const number = (value, digits = 5) =>
    Number.isFinite(Number(value))
      ? Number(value).toFixed(digits)
      : "—";

  const performanceData = result ? [
    {
      name: "Encryption",
      AES: Number(aes.encryption_time || 0),
      ChaCha: Number(chacha.encryption_time || 0)
    },
    {
      name: "Decryption",
      AES: Number(aes.decryption_time || 0),
      ChaCha: Number(chacha.decryption_time || 0)
    }
  ] : [];

  const rocData = ml.roc_curve?.fpr?.map((fpr, index) => ({
    fpr,
    tpr: ml.roc_curve.tpr[index]
  })) || [];

  const metrics = [
    { name: "Accuracy", value: ml.accuracy },
    { name: "Precision", value: ml.precision },
    { name: "Recall", value: ml.recall },
    { name: "F1 Score", value: ml.f1_score },
    { name: "ROC-AUC", value: ml.roc_auc }
  ];

  const confusion = ml.confusion_matrix;

  return (
    <div className="app">
      <header className="header">
        <a className="brand" href="#top">
          <span className="brand-mark">CV</span>
          <span>CipherVision</span>
        </a>
        <span className="header-tag">IMAGE SECURITY LAB</span>
      </header>

      <main className="main-container" id="top">
        <section className="hero">
          <p className="eyebrow">CYBERSECURITY · ENCRYPTION · ANALYSIS</p>
          <h1>
            Image Encryption
            <span> Comparison Platform</span>
          </h1>
          <p className="hero-description">
            Analyze and compare AES-GCM and ChaCha20-Poly1305
            image encryption. Evaluate cryptographic performance
            and explore ciphertext classification using machine learning.
          </p>
          <div className="hero-pills">
            <span>AES-GCM</span>
            <span>ChaCha20-Poly1305</span>
            <span>ML Evaluation</span>
          </div>
        </section>

        <section className="upload-card">
          <div className="section-heading">
            <div className="step-number">01</div>
            <div>
              <h2>Image input</h2>
              <p>Select an image file to begin the encryption experiment.</p>
            </div>
          </div>

          <label className="upload-area">
            <input
              type="file"
              accept="image/*"
              onChange={handleFile}
              hidden
            />
            <div className="upload-symbol">↑</div>
            <h3>{file ? file.name : "Select an image to upload"}</h3>
            <p>Click to browse · PNG, JPG, JPEG, BMP, WEBP and other image formats</p>
            <span className="browse-tag">Browse files</span>
          </label>

          {preview && (
            <div className="preview-container">
              <img src={preview} alt="Selected image preview" />
              <div className="preview-info">
                <strong>{file.name}</strong>
                <p>{(file.size / 1024).toFixed(2)} KB · Ready for processing</p>
              </div>
              <span className="ready-tag">READY</span>
            </div>
          )}

          <button
            className="compare-button"
            onClick={compare}
            disabled={!file || loading}
          >
            {loading ? "Processing image..." : "Run encryption comparison"}
            {!loading && <span>→</span>}
          </button>

          {error && <div className="error-message">{error}</div>}
        </section>

        {result && (
          <div className="results">
            <section className="results-section">
              <div className="section-heading">
                <div className="step-number">02</div>
                <div>
                  <h2>Algorithm comparison</h2>
                  <p>Encryption and decryption performance for the selected image.</p>
                </div>
              </div>

              <div className="algorithm-grid">
                <div className="algorithm-card">
                  <div className="algorithm-header">
                    <div>
                      <span className="algorithm-label">ALGORITHM 01</span>
                      <h3>AES-GCM</h3>
                    </div>
                    <span className="algorithm-tag">AES · 256-bit</span>
                  </div>
                  <p className="algorithm-description">
                    Authenticated encryption with associated data.
                  </p>
                  <div className="algorithm-stat">
                    <span>Encryption time</span>
                    <strong>{number(aes.encryption_time)} s</strong>
                  </div>
                  <div className="algorithm-stat">
                    <span>Decryption time</span>
                    <strong>{number(aes.decryption_time)} s</strong>
                  </div>
                  <div className="algorithm-stat">
                    <span>Ciphertext entropy</span>
                    <strong>{number(aes.entropy, 6)} bits</strong>
                  </div>
                </div>

                <div className="algorithm-card">
                  <div className="algorithm-header">
                    <div>
                      <span className="algorithm-label">ALGORITHM 02</span>
                      <h3>ChaCha20-Poly1305</h3>
                    </div>
                    <span className="algorithm-tag">STREAM CIPHER</span>
                  </div>
                  <p className="algorithm-description">
                    Authenticated stream encryption with Poly1305.
                  </p>
                  <div className="algorithm-stat">
                    <span>Encryption time</span>
                    <strong>{number(chacha.encryption_time)} s</strong>
                  </div>
                  <div className="algorithm-stat">
                    <span>Decryption time</span>
                    <strong>{number(chacha.decryption_time)} s</strong>
                  </div>
                  <div className="algorithm-stat">
                    <span>Ciphertext entropy</span>
                    <strong>{number(chacha.entropy, 6)} bits</strong>
                  </div>
                </div>
              </div>
            </section>

            <section className="chart-card">
              <div className="section-heading">
                <div>
                  <h2>Performance analysis</h2>
                  <p>Encryption and decryption execution time in seconds.</p>
                </div>
              </div>
              <div className="chart-container">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={performanceData} barGap={12}>
                    <CartesianGrid strokeDasharray="3 3" vertical={false} stroke="#e8edf3" />
                    <XAxis dataKey="name" tick={{ fill: "#718096", fontSize: 12 }} />
                    <YAxis tick={{ fill: "#718096", fontSize: 12 }} />
                    <Tooltip />
                    <Legend />
                    <Bar dataKey="AES" fill="#2878a5" radius={[4, 4, 0, 0]} />
                    <Bar dataKey="ChaCha" fill="#20a39e" radius={[4, 4, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </section>

            <section className="visual-section">
              <div className="section-heading">
                <div className="step-number">03</div>
                <div>
                  <h2>Ciphertext visualization</h2>
                  <p>Visual representation of the original and encrypted image data.</p>
                </div>
              </div>

              <div className="visual-grid">
                <div className="visual-card">
                  <h3>Original image</h3>
                  <img src={preview} alt="Original image" />
                  <span>Input image</span>
                </div>
                <div className="visual-card">
                  <h3>AES-GCM ciphertext</h3>
                  <img
                    src={`${API}${aes.visualization}`}
                    alt="AES encrypted visualization"
                  />
                  <span>Encrypted representation</span>
                </div>
                <div className="visual-card">
                  <h3>ChaCha20 ciphertext</h3>
                  <img
                    src={`${API}${chacha.visualization}`}
                    alt="ChaCha encrypted visualization"
                  />
                  <span>Encrypted representation</span>
                </div>
              </div>
            </section>

            <section className="ml-section">
              <div className="section-heading">
                <div className="step-number">04</div>
                <div>
                  <h2>Machine learning evaluation</h2>
                  <p>Classification of encrypted data using statistical features.</p>
                </div>
              </div>

              {ml.status === "success" ? (
                <>
                  <div className="ml-intro">
                    <div className="ml-mark">ML</div>
                    <div>
                      <strong>Logistic Regression Classifier</strong>
                      <p>
                        A model trained on statistical features extracted
                        from encrypted byte windows.
                      </p>
                    </div>
                  </div>

                  <div className="metric-grid">
                    {metrics.map((metric) => (
                      <div className="metric-card" key={metric.name}>
                        <p>{metric.name}</p>
                        <h3>
                          {Number.isFinite(Number(metric.value))
                            ? `${(Number(metric.value) * 100).toFixed(2)}%`
                            : "—"}
                        </h3>
                        <div className="metric-track">
                          <div
                            className="metric-fill"
                            style={{
                              width: `${Math.max(0, Math.min(100, Number(metric.value) * 100))}%`
                            }}
                          />
                        </div>
                      </div>
                    ))}
                  </div>

                  <div className="ml-grid">
                    <div className="chart-card">
                      <h3>ROC curve</h3>
                      <p>True positive rate against false positive rate.</p>
                      <div className="chart-container">
                        <ResponsiveContainer width="100%" height="100%">
                          <LineChart data={rocData}>
                            <CartesianGrid strokeDasharray="3 3" stroke="#e8edf3" />
                            <XAxis
                              dataKey="fpr"
                              type="number"
                              domain={[0, 1]}
                              tick={{ fill: "#718096", fontSize: 12 }}
                              label={{ value: "False Positive Rate", position: "insideBottom", offset: -5 }}
                            />
                            <YAxis
                              type="number"
                              domain={[0, 1]}
                              tick={{ fill: "#718096", fontSize: 12 }}
                              label={{ value: "True Positive Rate", angle: -90, position: "insideLeft" }}
                            />
                            <Tooltip />
                            <Line
                              type="linear"
                              dataKey="tpr"
                              stroke="#2878a5"
                              strokeWidth={2.5}
                              dot={false}
                            />
                          </LineChart>
                        </ResponsiveContainer>
                      </div>
                      <div className="auc-label">
                        ROC-AUC: {number(Number(ml.roc_auc) * 100, 2)}%
                      </div>
                    </div>

                    <div className="chart-card">
                      <h3>Confusion matrix</h3>
                      <p>Actual classes compared with predicted classes.</p>
                      {confusion && (
                        <div className="confusion-wrap">
                          <div className="matrix-label">Predicted class</div>
                          <div className="confusion-matrix">
                            <div className="matrix-cell matrix-heading">AES</div>
                            <div className="matrix-cell matrix-heading">ChaCha</div>
                            <div className="matrix-cell matrix-heading">AES</div>
                            <div className="matrix-cell">{confusion[0][0]}</div>
                            <div className="matrix-cell">{confusion[0][1]}</div>
                            <div className="matrix-cell matrix-heading">ChaCha</div>
                            <div className="matrix-cell">{confusion[1][0]}</div>
                            <div className="matrix-cell">{confusion[1][1]}</div>
                          </div>
                          <div className="matrix-caption">
                            Rows: actual classes · Columns: predicted classes
                          </div>
                        </div>
                      )}
                    </div>
                  </div>

                  <div className="sample-info">
                    <strong>Dataset details</strong>
                    <p>
                      AES windows: {ml.samples?.aes ?? "—"} ·
                      ChaCha windows: {ml.samples?.chacha ?? "—"} ·
                      Training samples: {ml.samples?.training ?? "—"} ·
                      Testing samples: {ml.samples?.testing ?? "—"}
                    </p>
                  </div>

                  <p className="research-note">
                    <strong>Research note:</strong> These metrics measure
                    how well the classifier identifies ciphertext type.
                    They do not measure encryption strength or prove that
                    one algorithm is more secure.
                  </p>
                </>
              ) : (
                <div className="notice-card">
                  <div className="notice-mark">!</div>
                  <div>
                    <h3>ML evaluation unavailable</h3>
                    <p>
                      {ml.message || "Additional data may be required to evaluate the classifier."}
                    </p>
                  </div>
                </div>
              )}
            </section>

            <section className="recommendation-card">
              <p className="eyebrow">EXPERIMENT SUMMARY</p>
              <h2>Algorithm recommendation</h2>
              <div className="recommendation-name">
                {recommendation.recommended_algorithm || "No recommendation available"}
              </div>
              <div className="score-row">
                <span>AES score: {number(recommendation.aes_score, 2)}</span>
                <span>ChaCha score: {number(recommendation.chacha_score, 2)}</span>
              </div>
              <p>
                Based on the timing and entropy inputs used by your
                recommendation module. This is an experimental ranking,
                not a security certification.
              </p>
            </section>
          </div>
        )}

        <footer className="footer">
          <p>CIPHERVISION · IMAGE SECURITY LAB</p>
          <span>AES-GCM · ChaCha20-Poly1305 · Machine Learning</span>
        </footer>
      </main>
    </div>
  );
}

export default App;
