let stream = null;
const video = document.getElementById("cameraVideo");
const placeholder = document.getElementById("cameraPlaceholder");
const start = document.getElementById("startCamera");
const stop = document.getElementById("stopCamera");
const check = document.getElementById("checkCamera");
const result = document.getElementById("cameraResult");

start?.addEventListener("click", async () => {
  try {
    stream = await navigator.mediaDevices.getUserMedia({video: true, audio: false});
    video.srcObject = stream; video.style.display = "block"; placeholder.style.display = "none";
    start.disabled = true; stop.disabled = false; check.disabled = false;
    result.textContent = "Camera is active. You can run the OpenCV camera check.";
  } catch (e) { result.textContent = "Camera permission was not granted or no camera was found."; }
});
stop?.addEventListener("click", () => {
  if (stream) stream.getTracks().forEach(t => t.stop());
  stream = null; video.srcObject = null; video.style.display = "none"; placeholder.style.display = "grid";
  start.disabled = false; stop.disabled = true; check.disabled = true;
  result.textContent = "Camera stopped.";
});
check?.addEventListener("click", async () => {
  if (!video.videoWidth) { result.textContent = "Start the camera first."; return; }
  const canvas = document.createElement("canvas");
  canvas.width = video.videoWidth; canvas.height = video.videoHeight;
  canvas.getContext("2d").drawImage(video, 0, 0);
  result.textContent = "Checking camera frame...";
  try {
    const response = await fetch("/interview/camera-check", {
      method: "POST", headers: {"Content-Type":"application/json"},
      body: JSON.stringify({image: canvas.toDataURL("image/jpeg", 0.75)})
    });
    const data = await response.json();
    result.textContent = data.message || "Camera check completed.";
  } catch (e) { result.textContent = "Could not reach the camera-check service."; }
});
window.addEventListener("beforeunload", () => { if (stream) stream.getTracks().forEach(t => t.stop()); });
