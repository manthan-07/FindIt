const alerts = document.querySelectorAll(".alert");

alerts.forEach((alertBox) => {
    setTimeout(() => {
        alertBox.classList.remove("show");
        setTimeout(() => alertBox.remove(), 200);
    }, 3500);
});

const imageInput = document.querySelector("input[type='file'][name='image']");

if (imageInput) {
    imageInput.addEventListener("change", () => {
        const fileName = imageInput.files.length ? imageInput.files[0].name : "No image selected";
        imageInput.title = fileName;
    });
}
