class Solution {
    public boolean canAliceWin(int[] nums) {
        int alice_sum=0;
        int bob_sum=0;
        for(int i=0;i<nums.length;i++){
            //all single
            if(nums[i]<10){
                alice_sum+=nums[i];
            }else{
                bob_sum+=nums[i];
            }
        }
        if(alice_sum>bob_sum){
            return true;
        }else{
            alice_sum=0;
            bob_sum=0;
            for(int i=0;i<nums.length;i++){
            //all double
            if(nums[i]>9&&nums[i]<100){
                alice_sum+=nums[i];
            }else{
                bob_sum+=nums[i];
                }
            }
        }
        if(alice_sum>bob_sum){
            return true;
        }else{
            return false;
        }
    }
}
