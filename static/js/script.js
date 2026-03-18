$(document).ready(function() {

    $(".remark-btn").click(function(e) {
      var markId = $(this).data("mark-id");
      var assignmentName = $(this).data("assignment");
      var remark = prompt("Please enter the reason for your remark request:");
      if (!remark || remark.trim() === "") {
        alert("Remark request cannot be empty.");
        return;
      }
      $.ajax({
        url: "/student/remark",
        method: "POST",
        data: {
          mark_id: markId,
          assignment_name: assignmentName,
          reason: remark
        },
        success: function(response) {
          alert("Remark request submitted successfully!");

          $("#remark-status-" + markId).text("Pending");
        },
      });
    });
  

    $("#enter-marks-form").submit(function(e) {
      var formData = $(this).serialize();
      $.ajax({
        url: "/instructor/enter_marks",
        method: "POST",
        data: formData,
        success: function(response) {
          alert("Marks updated successfully!");
          location.reload();
        },
      });
    });
  });
  