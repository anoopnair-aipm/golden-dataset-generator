# Web Application Guide

## Overview

The Golden Dataset Generator now includes a beautiful, user-friendly **web application** that allows users to generate datasets without using the command line!

## Features

✨ **Interactive Web UI**
- Select from available schemas
- Choose dataset size (small, medium, large, or custom)
- Set reproducibility seed
- Preview generated data
- Download as JSON

🎨 **Modern Interface**
- Beautiful gradient design
- Responsive (works on desktop, tablet, mobile)
- Real-time validation results
- Loading indicators
- Error handling

📊 **Data Visualization**
- Statistics (total records, sample size, fields)
- Sample records preview (first 10)
- Validation status
- Detailed error reporting

## Installation

### 1. Install Dependencies

```bash
cd /Users/anoopnair/my_Claude_workSpace/goldenDataSet

# Install required packages
pip install flask flask-cors
```

Or install everything:
```bash
pip install -r requirements.txt
```

### 2. Run the Web Application

```bash
python app.py
```

You should see:
```
 * Running on http://127.0.0.1:5000
 * Press CTRL+C to quit
```

### 3. Open in Browser

Go to: **http://localhost:5000**

## Using the Web Application

### Step 1: Select a Schema

1. Click the **"Schema"** dropdown
2. Choose from available schemas:
   - **User Dataset** (12 fields: id, username, email, etc.)
   - **Product Dataset** (13 fields: sku, name, price, etc.)

### Step 2: View Schema Details

Once you select a schema, you'll see:
- **Description**: What the dataset is for
- **Field Count**: Number of fields
- **Available Fields**: List of all fields that will be generated

### Step 3: Choose Dataset Size

Select one of:
- **Small** (500 records) - < 1 second - Best for: Development & testing
- **Medium** (50,000 records) - 5-30 seconds - Best for: Integration testing
- **Large** (1,000,000 records) - 2-10 minutes - Best for: Performance testing
- **Custom** - Enter any number of records

### Step 4: Optional Settings

**Seed**: For reproducible results
- Use the same seed to generate identical datasets
- Default: 12345
- Leave blank or change for different data

**Validation**: Ensures data quality
- Checked by default
- Shows validation results after generation
- Reports any data quality issues

### Step 5: Generate

Click the **"Generate"** button

You'll see:
1. Loading spinner while generation is in progress
2. Once complete, your data preview appears

### Step 6: View Results

#### Dataset Statistics
- **Total Records**: How many records were generated
- **Preview (Sample)**: How many shown in preview (max 10)
- **Fields per Record**: Number of fields

#### Sample Records
- Table showing first 10 records
- Scrollable for many fields
- See actual generated data

#### Validation Results
If validation is enabled:
- **✓ VALID** - All data passes quality checks
- **✗ INVALID** - Lists all validation errors found

### Step 7: Download

Click **"Download JSON"** to get your dataset

A JSON file will be downloaded:
- Filename: `dataset_[timestamp].json`
- Contains complete dataset with metadata
- Ready to use in your applications

## API Endpoints

The web app uses these REST API endpoints:

```
GET  /api/schemas              - List all available schemas
GET  /api/schema/<id>          - Get schema details
POST /api/generate             - Generate a dataset
GET  /api/download/<id>        - Download dataset as JSON
GET  /api/sizes                - Get size information
GET  /api/health               - Health check
```

## Example Usage Scenarios

### Scenario 1: Quick Test Data for Development

1. Select: User Dataset
2. Size: Small (500 records)
3. Seed: 12345
4. Click Generate
5. Download immediately

⏱️ Takes less than 1 second!

### Scenario 2: Reproducible Integration Test Data

1. Select: Product Dataset
2. Size: Medium
3. Seed: 99999 (for consistency across test runs)
4. Enable Validation
5. Generate and download

✓ Same seed = same data every time

### Scenario 3: Performance Testing

1. Select: User Dataset
2. Size: Large
3. Seed: 42
4. Generate

⏱️ Takes a few minutes, generates 1 million records

### Scenario 4: Custom Count for Specific Needs

1. Select: Product Dataset
2. Size: Custom
3. Enter: 5000 (or any number)
4. Generate and download

## Troubleshooting

### Port Already in Use

If you get "Address already in use" error:

```bash
# Kill the existing process
lsof -ti:5000 | xargs kill -9

# Or use a different port
python app.py --port 5001
```

### Flask Not Found

Install Flask:
```bash
pip install flask flask-cors
```

### Generation Taking Too Long

For large datasets:
- Start with **Medium** (50,000) size
- Or use **Custom** with a smaller number
- Large (1M) will take several minutes

### Browser Shows Blank Page

1. Check that Flask is running (you should see "Running on..." message)
2. Make sure you're on `http://localhost:5000` (not `https://`)
3. Hard refresh: Ctrl+Shift+R (Windows/Linux) or Cmd+Shift+R (Mac)

### Download Not Working

1. Check browser console (F12)
2. Ensure dataset was generated successfully
3. Try downloading again
4. Check your Downloads folder

## Features Explained

### Schema Selection
- Shows all available schemas from `schemas/` folder
- Displays field count for each
- Shows details when you select one
- Easy to add custom schemas

### Validation
- **Enabled by default** - recommended
- Checks data types and formats
- Validates field constraints
- Detects cross-field issues
- Shows first 10 errors if any

### Reproducibility
- Same seed = identical dataset every time
- Perfect for testing
- Share seed with team for consistency
- Default seed: 12345

### Download
- Downloads full dataset with metadata
- JSON format (universal compatibility)
- Includes generation information
- Ready for immediate use

## Customization

### Adding Custom Schemas

1. Create a new JSON schema in `schemas/` folder
   - Name it `yourname-dataset.json`
   - Follow the format in `user-dataset.json`

2. Restart the Flask app

3. Your schema appears in the dropdown!

Example schema: `schemas/custom-dataset.json`

### Styling Changes

Edit `templates/index.html` to customize:
- Colors (lines 18-20 for gradient)
- Layout (CSS grid)
- Typography (font-family, sizes)
- Button styles
- Colors

### API Integration

Use the REST APIs in your own apps:

```javascript
// JavaScript example
const response = await fetch('/api/generate', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
        schema_id: 'user',
        size: 'small',
        seed: 42,
        validate: true
    })
});
const dataset = await response.json();
console.log(dataset);
```

## Deployment

### Local Development
```bash
python app.py
```

### Production Deployment (Heroku)

1. Create `Procfile`:
```
web: gunicorn app:app
```

2. Deploy:
```bash
heroku create
git push heroku main
```

### Production Deployment (Docker)

Create `Dockerfile`:
```dockerfile
FROM python:3.9
WORKDIR /app
COPY requirements.txt .
RUN pip install -r requirements.txt
COPY . .
CMD ["gunicorn", "--bind", "0.0.0.0:5000", "app:app"]
```

Build and run:
```bash
docker build -t golden-dataset .
docker run -p 5000:5000 golden-dataset
```

## Performance Notes

### Generation Times
- **Small (500)**: < 1 second
- **Medium (50K)**: 5-30 seconds
- **Large (1M)**: 2-10 minutes (depends on system)

### Memory Usage
- Small: ~50 MB
- Medium: ~500 MB
- Large: ~2-5 GB (best on server with RAM)

### Optimization Tips
- For frequent small generations: Keep browser tab open
- For large datasets: Generate on server, not local machine
- Use seeding for reproducibility

## Support

- **Documentation**: See README.md
- **Command Line Tool**: Use `python generate.py`
- **Issues**: Check GitHub repository
- **Custom Schemas**: See `schemas/README.md`

## Browser Compatibility

Works on:
- ✓ Chrome/Edge (latest)
- ✓ Firefox (latest)
- ✓ Safari (latest)
- ✓ Mobile browsers (responsive)

## Next Steps

1. **Try it now**: `python app.py` and visit localhost:5000
2. **Create a schema**: Add your own in `schemas/`
3. **Deploy online**: Use Docker or Heroku
4. **Share with team**: Everyone can generate data!

---

**Enjoy generating golden datasets!** 🎉
