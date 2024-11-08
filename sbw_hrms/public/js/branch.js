frappe.ui.form.on("Branch", {
  refresh(frm) {
    let latlngs = frm.doc.custom_latitudes_and_longitudes
      .split("],")
      .map((coord) =>
        coord.replace("[", "").replace("]", "").split(",").map(Number)
      );
    if (
      frm.fields_dict["custom_map"] &&
      frm.doc.custom_latitudes_and_longitudes
    ) {
      const map = frm.fields_dict["custom_map"].map;
      map.setZoom(10);
      if (map) {
        var polygon = L.polygon(latlngs, {
          color: "red",
          weight: 2,
          opacity: 0.8,
          fillColor: "blue",
          fillOpacity: 0.5,
          smoothFactor: 1,
        }).addTo(map);
        map.fitBounds(polygon.getBounds());
        map.setZoom(16);
        polygon.bindPopup(frm.doc.name).openPopup();
        polygon.on("click", function () {
          map.setZoom(18);
          map.panTo(polygon.getBounds().getCenter());
        });
      } else {
        console.log("Map is not initialized yet.");
      }
    }
  },
  validate(frm) {
    let latlngs = frm.doc.custom_latitudes_and_longitudes
      .split("],")
      .map((coord) =>
        coord.replace("[", "").replace("]", "").split(",").map(Number)
      );
    if (
      frm.fields_dict["custom_map"] &&
      frm.doc.custom_latitudes_and_longitudes
    ) {
      const map = frm.fields_dict["custom_map"].map;
      map.setZoom(10);
      if (map) {
        var polygon = L.polygon(latlngs, {
          color: "red",
          weight: 2,
          opacity: 0.8,
          fillColor: "blue",
          fillOpacity: 0.5,
          smoothFactor: 1,
        }).addTo(map);
        map.fitBounds(polygon.getBounds());
        map.setZoom(16);
        polygon.bindPopup(frm.doc.name).openPopup();
        polygon.on("click", function () {
          map.setZoom(18);
          map.panTo(polygon.getBounds().getCenter());
        });
      } else {
        console.log("Map is not initialized yet.");
      }
    }
  },
});
