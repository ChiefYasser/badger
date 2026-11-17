/* FR : Confort de saisie uniquement. Aucune decision de securite n'est prise ici : le serveur
   revalide tout. Le script est servi par l'application elle-meme, conformement a la politique de
   securite du contenu qui interdit le code en ligne et les origines tierces.
   EN : Input comfort only. No security decision is taken here: the server revalidates everything.
   The script is served by the application itself, in line with the content security policy which
   forbids inline code and third-party origins. */

(function () {
  "use strict";

  /* FR : Champ du code : on ne garde que les chiffres et on soumet a six caracteres.
     EN : Code field: keep digits only and submit at six characters. */
  var champ = document.querySelector("[data-code]");
  if (champ) {
    champ.addEventListener("input", function () {
      var propre = champ.value.replace(/\D/g, "").slice(0, 6);
      if (propre !== champ.value) { champ.value = propre; }
      if (propre.length === 6 && champ.form) {
        champ.form.requestSubmit ? champ.form.requestSubmit() : champ.form.submit();
      }
    });

    /* FR : Collage d'un code depuis le gestionnaire de mots de passe.
       EN : Pasting a code from the password manager. */
    champ.addEventListener("paste", function (evenement) {
      var colle = (evenement.clipboardData || window.clipboardData).getData("text") || "";
      var chiffres = colle.replace(/\D/g, "").slice(0, 6);
      if (chiffres) {
        evenement.preventDefault();
        champ.value = chiffres;
        champ.dispatchEvent(new Event("input"));
      }
    });
  }

  /* FR : Secondes restantes dans la fenetre TOTP courante, calculees sur l'horloge du poste.
     Purement indicatif : la validation reste cote serveur.
     EN : Seconds remaining in the current TOTP window, from the workstation clock. Purely
     indicative: validation stays on the server. */
  var minuterie = document.querySelector("[data-minuterie]");
  var restant = document.querySelector("[data-restant]");
  if (minuterie && restant) {
    var rafraichir = function () {
      var secondes = 30 - (Math.floor(Date.now() / 1000) % 30);
      restant.textContent = String(secondes);
    };
    rafraichir();
    setInterval(rafraichir, 1000);
  }
})();
