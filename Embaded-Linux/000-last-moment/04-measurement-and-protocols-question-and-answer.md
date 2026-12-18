# Measurements and protocols Q&A

## Important scenario Q&A

**Q. An operator changes units while an alarm threshold is set. What should remain invariant?**

**A.** Store the threshold in canonical units and convert at display and input boundaries. Test that the same physical sample triggers the same alarm.

**Q. What fields should a measurement event carry?**

**A.** Include device or session identity, value and unit, acquisition timestamp, sequence information and quality. Include calibration provenance when the product needs it.

**Q. How do accuracy, precision and resolution differ?**

**A.** Accuracy describes closeness to a reference. Precision describes repeatability. Resolution describes the smallest distinguishable increment. Displaying more decimal places cannot establish any of them.

**Q. How do you show zero, invalid or stale data?**

**A.** A valid zero is a number. Invalid data needs a quality state. Stale data needs a freshness indication and the last acquisition time. A chart should show missing data as a gap where appropriate.

**Q. Why keep acquisition rate separate from chart update rate?**

**A.** The instrument may sample faster than the browser can render. Publish bounded windows or min/max summaries for visualization and preserve raw records independently when required.

**Q. How do Modbus RTU and TCP differ?**

**A.** RTU typically frames serial messages with a CRC. Modbus TCP uses its TCP-specific header. Confirm register layout, scaling, addressing and byte order with the instrument contract.

**Q. Does a CRC authenticate a reading?**

**A.** No. It detects many accidental errors. Trust and integrity against intentional modification require independent authenticated controls.
