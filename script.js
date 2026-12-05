const navButtons = document.querySelectorAll(".nav-link");
const pages = document.querySelectorAll(".page");

function showPage(pageId, button) {
  pages.forEach(page => page.classList.toggle("active", page.id === pageId));
  navButtons.forEach(btn => btn.classList.toggle("active", btn.dataset.page === pageId));
  window.scrollTo({top: 0, behavior: "smooth"});
}
navButtons.forEach(button => button.addEventListener("click", () => showPage(button.dataset.page, button)));

const classLabels = ["Dermason","Sira","Seker","Horoz","Cali","Barbunya","Bombay"];
const classCounts = [3546,2636,2027,1928,1630,1322,522];
const chartOptions = {responsive:true, plugins:{legend:{display:false}}, scales:{y:{beginAtZero:true,grid:{color:"#edf1f5"},ticks:{color:"#738397"}},x:{grid:{display:false},ticks:{color:"#738397"}}}};
function makeClassChart(id) {
  const el = document.getElementById(id);
  if (!el || !window.Chart) return;
  new Chart(el, {type:"bar",data:{labels:classLabels,datasets:[{data:classCounts,backgroundColor:"#4b83b1",borderRadius:6,maxBarThickness:38}]},options:chartOptions});
}
makeClassChart("classChart");
makeClassChart("dataClassChart");

const modelCanvas = document.getElementById("modelChart");
if (modelCanvas && window.Chart) {
  new Chart(modelCanvas, {
    type:"bar",
    data:{labels:["Gradient Boosting","SVM","XGBoost","Logistic Regression","Random Forest","KNN","Decision Tree"],
      datasets:[{label:"Macro F1",data:[0.9394,0.9393,0.9373,0.9366,0.9348,0.9303,0.9122],backgroundColor:"#3c78a8",borderRadius:6}]},
    options:{...chartOptions,indexAxis:"y",scales:{x:{min:0.88,max:1,grid:{color:"#edf1f5"}},y:{grid:{display:false}}}}
  });
}

const features = ["Area","Perimeter","MajorAxisLength","MinorAxisLength","AspectRation","Eccentricity","ConvexArea","EquivDiameter","Extent","Solidity","roundness","Compactness","ShapeFactor1","ShapeFactor2","ShapeFactor3","ShapeFactor4"];
const featureInputs = document.getElementById("featureInputs");
if (featureInputs) {
  featureInputs.innerHTML = features.map(f => `<div class="input-field"><label for="${f}">${f}</label><input id="${f}" name="${f}" type="number" step="any" required placeholder="Masukkan nilai ${f}"></div>`).join("");
}
const form = document.getElementById("predictionForm");
if (form) {
  form.addEventListener("submit", async event => {
    event.preventDefault();
    const result = document.getElementById("predictionResult");
    const data = {};
    features.forEach(f => data[f] = document.getElementById(f).value);
    result.className = "prediction-result";
    result.textContent = "Memproses prediksi...";
    try {
      const response = await fetch("/api/predict", {method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(data)});
      const payload = await response.json();
      if (!response.ok || !payload.ok) throw new Error(payload.message || "Prediksi belum dapat dilakukan.");
      let html = `<strong>Hasil prediksi: ${payload.prediction}</strong>`;
      if (payload.probabilities && Object.keys(payload.probabilities).length) {
        html += "<br>Probabilitas kelas: " + Object.entries(payload.probabilities).map(([k,v]) => `${k}: ${v}%`).join(" · ");
      }
      result.className = "prediction-result success";
      result.innerHTML = html;
    } catch (error) {
      result.className = "prediction-result error";
      result.textContent = error.message;
    }
  });
}
