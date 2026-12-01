# Sydney Airbnb pricing and listing-photo colour

**CUHK STAT3011 · Group 9 course project**

The team asked whether dominant colour groups extracted from listing photos added predictive information beyond structured listing attributes such as room type, capacity, and location. The course project compared regression models and examined how error changed after adding hue-based groups.

The linear-model comparisons in the original notebook showed little change in MAE or RMSE when colour groups were added. Some later comparisons, including the random-forest and neural-network colour analyses, evaluated predictions on the same observations used to fit the model. Those numbers describe in-sample fit. A difference in fitted price across colour groups also does not establish that changing a photo would change the rental price.

## Runnable portfolio companion

[airbnb_color_ablation.py](airbnb_color_ablation.py) is a new companion to the team project. It illustrates a matched feature-ablation design using a common holdout, identical preprocessing rules, and the same models for both feature sets. It does not reproduce the group's empirical results. The original class notebook, listing records, and photos are outside the scope of this companion.

With NumPy, pandas, and scikit-learn installed, run:

```sh
python airbnb_color_ablation.py
```

The default dataset is simulated. To use a prepared dataset, pass `--csv path/to/listings.csv`. Expected columns are `price`, `bedrooms`, `bathrooms`, `accommodates`, `room_type`, `neighbourhood`, and `dominant_color`. The script groups the split by host when `host_id` is present, complete for all retained rows, and has at least two distinct values. Otherwise it uses a row-level split. The reported changes are colour-model error minus baseline error. Negative values favour including colour.
