function togglePassword(inputId, buttonId) {
  const password = document.getElementById(inputId);
  const button = document.getElementById(buttonId);
  const icon = button.querySelector("i");
  button.addEventListener("click", () => {
    if (password.type === "password") {
      password.type = "text";
      icon.classList.replace("fa-eye", "fa-eye-slash");
    } else {
      password.type = "password";
      icon.classList.replace("fa-eye-slash", "fa-eye");
    }
  });
}
togglePassword("signupPassword", "toggleSignupPassword");
togglePassword("confirmPassword", "toggleConfirmPassword");
