class Solution {
    public int xorOperation(int n, int start) {
        int[] nums = new int[n];
        int bit=0;
        outer:
        for(int i=0;i<n;i++){
            nums[i]=start+2*i;
            if(i==0){
                bit=nums[i];
            }else{
                bit=bit^nums[i];
            }

        }
        // int bit=nums[0];
        // for(int i=1;i<n;i++){

        // }
        return bit;
    }
}
