try {
    const response = await fetch(`https://grocery-backend-ok4z.onrender.com/getOrderDetails?order_id=${orderId}`);
    const data = await response.json();

    if (response.ok) {
        console.log('API Response:', data);  // Log the API response for debugging
        
        const qrCodeBase64 = `data:image/png;base64,${data.qr_code_data}`;
        qrContainer.innerHTML = `
            <h3>Order ID: ${data.order_id}</h3>
            <p>Total Amount: ₹${data.total}</p>
            <p>Click the QR code to view in a new tab:</p>
            <a href="${qrCodeBase64}" target="_blank">
                <img src="${qrCodeBase64}" alt="QR Code" />
            </a>
            <p><small>Click the image above to open the QR code in a new tab</small></p>
        `;
    } else {
        console.error("Error fetching QR code:", data.error);  // Log the error response
        qrContainer.innerHTML = `<p style="color: red;">Error: ${data.error}</p>`;
    }
} catch (error) {
    console.error("Error fetching QR code:", error);
    qrContainer.innerHTML = `<p style="color: red;">Failed to fetch QR code</p>`;
}
